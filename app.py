from flask import Flask, render_template, request, session, redirect, url_for, flash
from database import get_db_connection
import re
from datetime import date

app = Flask(__name__)
app.secret_key = 'virtualmuseum_secure_key'


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/gallery')
def gallery():
    try:
        search = request.args.get('search', '')
        era    = request.args.get('era', '')
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        query  = "SELECT * FROM Artifacts WHERE 1=1"
        params = []
        if search:
            query += " AND (title LIKE %s OR description LIKE %s)"
            params.extend([f'%{search}%', f'%{search}%'])
        if era and era != 'All Eras':
            query += " AND era = %s"
            params.append(era)
        cursor.execute(query, params)
        artifacts = cursor.fetchall()
        conn.close()
        return render_template('gallery.html', artifacts=artifacts)
    except Exception as e:
        print(f"Gallery Error: {e}")
        flash('Could not load the gallery.', 'danger')
        return redirect(url_for('index'))


@app.route('/artifact/<int:id>')
def artifact_details(id):
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT a.*, ar.name AS artist_name, ar.nationality, ar.bio
            FROM Artifacts a
            LEFT JOIN Artists ar ON a.artist_id = ar.artist_id
            WHERE a.artifact_id = %s
        """, (id,))
        artifact = cursor.fetchone()
        tags = []
        if artifact:
            cursor.execute("""
                SELECT t.name FROM Tags t
                JOIN Artifact_Tag at2 ON t.tag_id = at2.tag_id
                WHERE at2.artifact_id = %s
            """, (id,))
            tags = [row['name'] for row in cursor.fetchall()]
        conn.close()
        if not artifact:
            flash('Artifact not found.', 'warning')
            return redirect(url_for('gallery'))
        return render_template('details.html', artifact=artifact, tags=tags)
    except Exception as e:
        print(f"Detail Error: {e}")
        flash('System error.', 'danger')
        return redirect(url_for('gallery'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            email    = request.form.get('email')
            password = request.form.get('password')
            conn     = get_db_connection()
            cursor   = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Users WHERE email=%s AND password=%s", (email, password))
            user = cursor.fetchone()
            if user:
                session['user_id'] = user['user_id']
                session['name']    = user['name']
                cursor.execute("SELECT * FROM Staff WHERE user_id=%s", (user['user_id'],))
                staff = cursor.fetchone()
                conn.close()
                if staff:
                    session['is_staff']   = True
                    session['is_visitor'] = False
                    session['role']       = staff.get('role', 'Staff')
                    flash(f'Welcome, {user["name"]}! Dashboard access granted.', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    session['is_staff']   = False
                    session['is_visitor'] = True
                    flash(f'Welcome back, {user["name"]}!', 'success')
                    return redirect(url_for('visitor_dashboard'))
            if conn: conn.close()
            flash('Invalid email or password.', 'danger')
        except Exception as e:
            print(f"Login Error: {e}")
            flash('Login service unavailable.', 'danger')
        return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            name        = request.form.get('name', '').strip()
            email       = request.form.get('email', '').strip()
            password    = request.form.get('password', '').strip()
            preferences = request.form.get('preferences', '').strip()

            if not name or not email or not password:
                flash('Name, email and password are required.', 'danger')
                return redirect(url_for('login') + '?tab=register')

            conn   = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT user_id FROM Users WHERE email=%s", (email,))
            if cursor.fetchone():
                flash('This email is already registered. Please login.', 'warning')
                conn.close()
                return redirect(url_for('login'))

            cursor.execute(
                "INSERT INTO Users (name, email, password) VALUES (%s,%s,%s)",
                (name, email, password)
            )
            new_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO Visitors (user_id, preferences, registration_date) VALUES (%s,%s,%s)",
                (new_id, preferences, date.today().isoformat())
            )
            conn.commit()
            conn.close()
            flash(f'Registration successful! Welcome, {name}. Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            print(f"Register Error: {e}")
            flash(f'Registration failed: {str(e)}', 'danger')
            return redirect(url_for('login'))
    return redirect(url_for('login'))


@app.route('/visitor_dashboard')
def visitor_dashboard():
    if not session.get('is_visitor'):
        flash('Please login as a visitor.', 'danger')
        return redirect(url_for('login'))
    try:
        uid    = session['user_id']
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT t.tour_id, t.title, t.description, t.created_at,
                   COUNT(tr.room_id) AS room_count
            FROM Tours t
            LEFT JOIN Tour_Room tr ON t.tour_id = tr.tour_id
            WHERE t.user_id = %s
            GROUP BY t.tour_id, t.title, t.description, t.created_at
        """, (uid,))
        my_tours = cursor.fetchall()

        cursor.execute("""
            SELECT vr.room_id, vr.room_name, vr.description,
                   COUNT(DISTINCT e.exhibition_id) AS exhibition_count,
                   COUNT(DISTINCT ea.artifact_id) AS artifact_count
            FROM VirtualRooms vr
            LEFT JOIN Exhibitions e ON vr.room_id = e.room_id
            LEFT JOIN Exhibition_Artifact ea ON e.exhibition_id = ea.exhibition_id
            GROUP BY vr.room_id, vr.room_name, vr.description
        """)
        rooms = cursor.fetchall()

        cursor.execute("""
            SELECT e.exhibition_id, e.title, e.theme, e.start_date, e.end_date,
                   vr.room_name, COUNT(ea.artifact_id) AS artifact_count
            FROM Exhibitions e
            LEFT JOIN VirtualRooms vr ON e.room_id = vr.room_id
            LEFT JOIN Exhibition_Artifact ea ON e.exhibition_id = ea.exhibition_id
            GROUP BY e.exhibition_id, e.title, e.theme, e.start_date, e.end_date, vr.room_name
            ORDER BY e.start_date DESC LIMIT 4
        """)
        recent_exhibitions = cursor.fetchall()

        cursor.execute("SELECT COUNT(*) AS total FROM Artifacts")
        total_artifacts = cursor.fetchone()['total']

        cursor.execute("SELECT preferences, registration_date FROM Visitors WHERE user_id=%s", (uid,))
        visitor_info = cursor.fetchone()
        conn.close()

        return render_template('visitor_dashboard.html',
                               my_tours=my_tours,
                               rooms=rooms,
                               recent_exhibitions=recent_exhibitions,
                               total_artifacts=total_artifacts,
                               visitor_info=visitor_info)
    except Exception as e:
        print(f"Visitor Dashboard Error: {e}")
        flash('Could not load your dashboard.', 'danger')
        return redirect(url_for('gallery'))


@app.route('/dashboard')
def dashboard():
    if not session.get('is_staff'):
        flash('Unauthorized! Staff only.', 'danger')
        return redirect(url_for('login'))
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) as total FROM Artifacts")
        total_count = cursor.fetchone()['total']

        cursor.execute("SELECT era, COUNT(*) as count FROM Artifacts GROUP BY era ORDER BY count DESC LIMIT 3")
        era_stats = cursor.fetchall()

        cursor.execute("""
            SELECT a.technique, COUNT(ea.artifact_id) AS artifact_count
            FROM Exhibitions e
            JOIN Exhibition_Artifact ea ON e.exhibition_id = ea.exhibition_id
            JOIN Artifacts a ON ea.artifact_id = a.artifact_id
            GROUP BY a.technique
            ORDER BY artifact_count DESC
        """)
        query1_theme_analysis = cursor.fetchall()

        cursor.execute("""
            SELECT a.name AS artist_name, COUNT(am.movement_id) AS movement_count
            FROM Artists a
            JOIN Artist_Movement am ON a.artist_id = am.artist_id
            GROUP BY a.artist_id, a.name
            HAVING COUNT(am.movement_id) > 2
            ORDER BY movement_count DESC
        """)
        query2_versatile_artists = cursor.fetchall()

        cursor.execute("""
            SELECT a.artifact_id, a.title, a.technique, a.era
            FROM Artifacts a
            LEFT JOIN Exhibition_Artifact ea ON a.artifact_id = ea.artifact_id
            WHERE ea.exhibition_id IS NULL
            LIMIT 20
        """)
        query3_never_exhibited = cursor.fetchall()

        selected_technique = request.args.get('technique', 'Oil Painting')
        cursor.execute("""
            SELECT DISTINCT vr.room_id, vr.room_name, e.title AS exhibition_title,
                   COALESCE(tr.sequence_order, vr.room_id) AS sort_order
            FROM VirtualRooms vr
            JOIN Exhibitions e ON vr.room_id = e.room_id
            JOIN Exhibition_Artifact ea ON e.exhibition_id = ea.exhibition_id
            JOIN Artifacts a ON ea.artifact_id = a.artifact_id
            LEFT JOIN Tour_Room tr ON vr.room_id = tr.room_id
            WHERE a.technique = %s
            ORDER BY sort_order
        """, (selected_technique,))
        query4_tour_route = cursor.fetchall()

        cursor.execute("""
            SELECT e1.exhibition_id AS id1, e1.title AS title1,
                   e2.exhibition_id AS id2, e2.title AS title2,
                   vr.room_name,
                   e1.start_date AS start1, e1.end_date AS end1,
                   e2.start_date AS start2, e2.end_date AS end2
            FROM Exhibitions e1
            JOIN Exhibitions e2
                ON e1.room_id = e2.room_id
                AND e1.exhibition_id < e2.exhibition_id
                AND e1.start_date < e2.end_date
                AND e1.end_date > e2.start_date
            JOIN VirtualRooms vr ON e1.room_id = vr.room_id
            ORDER BY vr.room_name
        """)
        query5_double_booking = cursor.fetchall()

        cursor.execute("""
            SELECT u.name as username, COUNT(a.artifact_id) as artifact_count
            FROM Users u JOIN Staff s ON u.user_id = s.user_id
            LEFT JOIN Artifacts a ON s.user_id = a.staff_id
            GROUP BY u.user_id, u.name ORDER BY artifact_count DESC
        """)
        staff_reports = cursor.fetchall()

        cursor.execute("""
            SELECT material, COUNT(*) as count FROM Artifacts
            GROUP BY material ORDER BY count DESC LIMIT 5
        """)
        material_analytics = cursor.fetchall()

        sort_by   = request.args.get('sort', 'artifact_id')
        direction = request.args.get('direction', 'desc')
        allowed   = ['artifact_id', 'title', 'era']
        if sort_by not in allowed: sort_by = 'artifact_id'
        if direction not in ['asc', 'desc']: direction = 'desc'
        cursor.execute(f"SELECT * FROM Artifacts ORDER BY {sort_by} {direction}")
        artifacts = cursor.fetchall()

        
        cursor.execute("""
            SELECT e.exhibition_id, e.title, e.theme, e.start_date, e.end_date,
                   vr.room_name, u.name AS staff_name
            FROM Exhibitions e
            LEFT JOIN VirtualRooms vr ON e.room_id = vr.room_id
            LEFT JOIN Staff s ON e.staff_id = s.user_id
            LEFT JOIN Users u ON s.user_id = u.user_id
            ORDER BY e.start_date DESC
        """)
        all_exhibitions = cursor.fetchall()

        cursor.execute("""
            SELECT a.artist_id, a.name, a.nationality, a.birth_year, a.death_year,
                   COUNT(DISTINCT am.movement_id) AS movement_count,
                   COUNT(DISTINCT art.artifact_id) AS artifact_count
            FROM Artists a
            LEFT JOIN Artist_Movement am ON a.artist_id = am.artist_id
            LEFT JOIN Artifacts art ON a.artist_id = art.artist_id
            GROUP BY a.artist_id, a.name, a.nationality, a.birth_year, a.death_year
            ORDER BY a.name
        """)
        all_artists = cursor.fetchall()

        cursor.execute("""
            SELECT t.tour_id, t.title, t.description, t.created_at,
                   u.name AS visitor_name, COUNT(tr.room_id) AS room_count
            FROM Tours t
            LEFT JOIN Visitors v ON t.user_id = v.user_id
            LEFT JOIN Users u ON v.user_id = u.user_id
            LEFT JOIN Tour_Room tr ON t.tour_id = tr.tour_id
            GROUP BY t.tour_id, t.title, t.description, t.created_at, u.name
            ORDER BY t.created_at DESC
        """)
        all_tours = cursor.fetchall()

        cursor.execute("SELECT room_id, room_name FROM VirtualRooms ORDER BY room_name")
        all_rooms = cursor.fetchall()

        conn.close()
        return render_template('dashboard.html',
                               artifacts=artifacts, sort_by=sort_by, direction=direction,
                               total_count=total_count, era_stats=era_stats,
                               staff_reports=staff_reports, material_analytics=material_analytics,
                               query1_theme_analysis=query1_theme_analysis,
                               query2_versatile_artists=query2_versatile_artists,
                               query3_never_exhibited=query3_never_exhibited,
                               query4_tour_route=query4_tour_route,
                               query5_double_booking=query5_double_booking,
                               selected_technique=selected_technique,
                               all_exhibitions=all_exhibitions,
                               all_artists=all_artists,
                               all_tours=all_tours,
                               all_rooms=all_rooms)
    except Exception as e:
        print(f"Dashboard Error: {e}")
        flash(f'System error: {e}', 'danger')
        return redirect(url_for('index'))

@app.route('/virtual_tour')
def virtual_tour():
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT vr.room_id, vr.room_name, vr.capacity, vr.description,
                   COUNT(DISTINCT e.exhibition_id) AS exhibition_count,
                   COUNT(DISTINCT ea.artifact_id)  AS artifact_count
            FROM VirtualRooms vr
            LEFT JOIN Exhibitions e ON vr.room_id = e.room_id
            LEFT JOIN Exhibition_Artifact ea ON e.exhibition_id = ea.exhibition_id
            GROUP BY vr.room_id, vr.room_name, vr.capacity, vr.description
            ORDER BY vr.room_id
        """)
        rooms = cursor.fetchall()
        cursor.execute("""
            SELECT t.tour_id, t.title, t.description, t.created_at,
                   u.name AS visitor_name, COUNT(tr.room_id) AS room_count
            FROM Tours t
            LEFT JOIN Visitors v ON t.user_id = v.user_id
            LEFT JOIN Users u ON v.user_id = u.user_id
            LEFT JOIN Tour_Room tr ON t.tour_id = tr.tour_id
            GROUP BY t.tour_id, t.title, t.description, t.created_at, u.name
            ORDER BY t.created_at DESC
        """)
        tours = cursor.fetchall()
        tour_routes = {}
        for tour in tours:
            cursor.execute("""
                SELECT vr.room_name, tr.sequence_order
                FROM Tour_Room tr JOIN VirtualRooms vr ON tr.room_id = vr.room_id
                WHERE tr.tour_id = %s ORDER BY tr.sequence_order
            """, (tour['tour_id'],))
            tour_routes[tour['tour_id']] = cursor.fetchall()
        conn.close()
        return render_template('virtual_tour.html', rooms=rooms, tours=tours, tour_routes=tour_routes)
    except Exception as e:
        print(f"Virtual Tour Error: {e}")
        flash('Virtual tour data could not be loaded.', 'danger')
        return render_template('virtual_tour.html', rooms=[], tours=[], tour_routes={})

@app.route('/exhibitions')
def exhibitions():
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.exhibition_id, e.title, e.theme, e.start_date, e.end_date,
                   vr.room_name, u.name AS staff_name,
                   COUNT(ea.artifact_id) AS artifact_count
            FROM Exhibitions e
            LEFT JOIN VirtualRooms vr ON e.room_id = vr.room_id
            LEFT JOIN Staff s ON e.staff_id = s.user_id
            LEFT JOIN Users u ON s.user_id = u.user_id
            LEFT JOIN Exhibition_Artifact ea ON e.exhibition_id = ea.exhibition_id
            GROUP BY e.exhibition_id, e.title, e.theme, e.start_date, e.end_date, vr.room_name, u.name
            ORDER BY e.start_date DESC
        """)
        all_exhibitions = cursor.fetchall()
        conn.close()
        return render_template('exhibitions.html', exhibitions=all_exhibitions)
    except Exception as e:
        print(f"Exhibitions Error: {e}")
        flash('Exhibitions could not be loaded.', 'danger')
        return redirect(url_for('index'))

@app.route('/artists')
def artists():
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT a.artist_id, a.name, a.bio, a.birth_year, a.death_year, a.nationality,
                   COUNT(DISTINCT am.movement_id) AS movement_count,
                   COUNT(DISTINCT art.artifact_id) AS artifact_count,
                   GROUP_CONCAT(DISTINCT m.name ORDER BY m.name SEPARATOR ', ') AS movements
            FROM Artists a
            LEFT JOIN Artist_Movement am ON a.artist_id = am.artist_id
            LEFT JOIN Movements m ON am.movement_id = m.movement_id
            LEFT JOIN Artifacts art ON a.artist_id = art.artist_id
            GROUP BY a.artist_id, a.name, a.bio, a.birth_year, a.death_year, a.nationality
            ORDER BY a.name
        """)
        all_artists = cursor.fetchall()
        conn.close()
        return render_template('artists.html', artists=all_artists)
    except Exception as e:
        print(f"Artists Error: {e}")
        flash('Artists could not be loaded.', 'danger')
        return redirect(url_for('index'))

@app.route('/admin/add', methods=['GET', 'POST'])
def add_artifact():
    if not session.get('is_staff'):
        flash('Staff only.', 'danger')
        return redirect(url_for('login'))
    if request.method == 'POST':
        try:
            raw_url = request.form.get('image_url', '').strip()
            match   = re.search(r'\[.*\]\((.*)\)', raw_url)
            if match: raw_url = match.group(1)
            clean_url = raw_url.replace('[','').replace(']','').replace('(','').replace(')','')
            conn   = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Artifacts (title,era,technique,material,dimensions,image_url,description,staff_id)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (request.form.get('title'), request.form.get('era'),
                  request.form.get('technique'), request.form.get('material'),
                  request.form.get('dimensions'), clean_url,
                  request.form.get('description'), session['user_id']))
            conn.commit(); conn.close()
            flash('Artifact added successfully.', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('add_artifact.html')

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def edit_artifact(id):
    if not session.get('is_staff'):
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        if request.method == 'POST':
            cursor.execute("""
                UPDATE Artifacts SET title=%s,era=%s,technique=%s,material=%s,
                dimensions=%s,image_url=%s,description=%s WHERE artifact_id=%s
            """, (request.form.get('title'), request.form.get('era'),
                  request.form.get('technique'), request.form.get('material'),
                  request.form.get('dimensions'), request.form.get('image_url'),
                  request.form.get('description'), id))
            conn.commit(); conn.close()
            flash('Artifact updated.', 'success')
            return redirect(url_for('dashboard'))
        cursor.execute("SELECT * FROM Artifacts WHERE artifact_id=%s", (id,))
        artifact = cursor.fetchone()
        conn.close()
        return render_template('edit_artifact.html', artifact=artifact)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/admin/delete/<int:id>')
def delete_artifact(id):
    if not session.get('is_staff'):
        flash('Permission denied.', 'danger')
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        conn.cursor().execute("DELETE FROM Artifacts WHERE artifact_id=%s", (id,))
        conn.commit(); conn.close()
        flash('Artifact deleted.', 'warning')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('dashboard'))

@app.route('/admin/exhibitions/add', methods=['POST'])
def add_exhibition():
    if not session.get('is_staff'):
        return redirect(url_for('login'))
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Exhibitions (title,theme,start_date,end_date,room_id,staff_id)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (request.form.get('title'), request.form.get('theme'),
              request.form.get('start_date'), request.form.get('end_date'),
              request.form.get('room_id'), session['user_id']))
        conn.commit(); conn.close()
        flash('Exhibition added.', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('dashboard') + '#tab-exhibitions')

@app.route('/admin/exhibitions/delete/<int:id>')
def delete_exhibition(id):
    if not session.get('is_staff'):
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        conn.cursor().execute("DELETE FROM Exhibitions WHERE exhibition_id=%s", (id,))
        conn.commit(); conn.close()
        flash('Exhibition deleted.', 'warning')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('dashboard') + '#tab-exhibitions')

@app.route('/admin/artists/add', methods=['POST'])
def add_artist():
    if not session.get('is_staff'):
        return redirect(url_for('login'))
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Artists (name,bio,birth_year,death_year,nationality)
            VALUES (%s,%s,%s,%s,%s)
        """, (request.form.get('name'), request.form.get('bio'),
              request.form.get('birth_year') or None,
              request.form.get('death_year') or None,
              request.form.get('nationality')))
        conn.commit(); conn.close()
        flash('Artist added.', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('dashboard') + '#tab-artists')

@app.route('/admin/artists/delete/<int:id>')
def delete_artist(id):
    if not session.get('is_staff'):
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        conn.cursor().execute("DELETE FROM Artists WHERE artist_id=%s", (id,))
        conn.commit(); conn.close()
        flash('Artist deleted.', 'warning')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('dashboard') + '#tab-artists')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out safely.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run()