"""
TripBoard — Travel Itinerary Planner
Flask backend: all routes, DB, helpers
"""

import os
import sqlite3
from datetime import datetime, date
from flask import (
    Flask, render_template, request,
    redirect, url_for, jsonify
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tripboard-secret-2025'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'tripboard.db')


# ═══════════════════════════════════════════════
#  DATABASE
# ═══════════════════════════════════════════════

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    # Trips
    c.execute('''
        CREATE TABLE IF NOT EXISTS trips (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            destination TEXT    NOT NULL,
            start_date  TEXT    NOT NULL,
            end_date    TEXT    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'Planning',
            notes       TEXT,
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    ''')

    # Activities (day-by-day)
    c.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_id     INTEGER NOT NULL,
            day_date    TEXT    NOT NULL,
            title       TEXT    NOT NULL,
            location    TEXT,
            start_time  TEXT,
            end_time    TEXT,
            notes       TEXT,
            created_at  TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
        )
    ''')

    # Accommodation
    c.execute('''
        CREATE TABLE IF NOT EXISTS accommodation (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_id         INTEGER NOT NULL,
            name            TEXT    NOT NULL,
            address         TEXT,
            checkin_date    TEXT    NOT NULL,
            checkout_date   TEXT    NOT NULL,
            booking_ref     TEXT,
            notes           TEXT,
            created_at      TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
        )
    ''')

    # Transport
    c.execute('''
        CREATE TABLE IF NOT EXISTS transport (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_id         INTEGER NOT NULL,
            type            TEXT    NOT NULL DEFAULT 'Flight',
            from_location   TEXT    NOT NULL,
            to_location     TEXT    NOT NULL,
            departure_time  TEXT,
            arrival_time    TEXT,
            booking_ref     TEXT,
            notes           TEXT,
            created_at      TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
        )
    ''')

    # Packing checklist
    c.execute('''
        CREATE TABLE IF NOT EXISTS packing (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_id     INTEGER NOT NULL,
            item        TEXT    NOT NULL,
            category    TEXT    NOT NULL DEFAULT 'General',
            packed      INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════

def trip_duration(start, end):
    """Return number of days in a trip."""
    try:
        d = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
        return max(d, 1)
    except Exception:
        return 1


def enrich_trip(row):
    d = dict(row)
    d['duration'] = trip_duration(d['start_date'], d['end_date'])
    return d


def get_trip_or_404(pid):
    conn = get_db()
    row = conn.execute('SELECT * FROM trips WHERE id=?', (pid,)).fetchone()
    conn.close()
    if not row:
        return None
    return enrich_trip(row)


# ═══════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════

@app.route('/')
def dashboard():
    conn = get_db()

    total_trips     = conn.execute('SELECT COUNT(*) FROM trips').fetchone()[0]
    upcoming_trips  = conn.execute("SELECT COUNT(*) FROM trips WHERE status='Upcoming'").fetchone()[0]
    completed_trips = conn.execute("SELECT COUNT(*) FROM trips WHERE status='Completed'").fetchone()[0]
    total_activities = conn.execute('SELECT COUNT(*) FROM activities').fetchone()[0]
    unpacked_items  = conn.execute('SELECT COUNT(*) FROM packing WHERE packed=0').fetchone()[0]

    recent_trips = [enrich_trip(r) for r in conn.execute(
        'SELECT * FROM trips ORDER BY start_date ASC LIMIT 4'
    ).fetchall()]

    conn.close()
    return render_template('dashboard.html',
        total_trips=total_trips,
        upcoming_trips=upcoming_trips,
        completed_trips=completed_trips,
        total_activities=total_activities,
        unpacked_items=unpacked_items,
        recent_trips=recent_trips,
    )


# ═══════════════════════════════════════════════
#  TRIPS — CRUD
# ═══════════════════════════════════════════════

@app.route('/trips')
def trips_list():
    q      = request.args.get('q', '').strip()
    status = request.args.get('status', '').strip()

    conn   = get_db()
    sql    = 'SELECT * FROM trips WHERE 1=1'
    params = []

    if q:
        sql   += ' AND (name LIKE ? OR destination LIKE ?)'
        like   = f'%{q}%'
        params += [like, like]

    sql += ' ORDER BY start_date ASC'
    rows = conn.execute(sql, params).fetchall()
    conn.close()

    trips = [enrich_trip(r) for r in rows]
    if status:
        trips = [t for t in trips if t['status'] == status]

    return render_template('trips.html', trips=trips, q=q, status=status)


@app.route('/trips/new', methods=['GET', 'POST'])
def trip_create():
    if request.method == 'POST':
        f = request.form
        conn = get_db()
        conn.execute('''
            INSERT INTO trips (name, destination, start_date, end_date, status, notes)
            VALUES (?,?,?,?,?,?)
        ''', (f['name'], f['destination'], f['start_date'],
              f['end_date'], f.get('status', 'Planning'), f.get('notes', '')))
        conn.commit()
        conn.close()
        return redirect(url_for('trips_list'))
    return render_template('trip_form.html', trip=None, action='Create')


@app.route('/trips/<int:tid>/edit', methods=['GET', 'POST'])
def trip_edit(tid):
    trip = get_trip_or_404(tid)
    if not trip:
        return 'Trip not found', 404

    if request.method == 'POST':
        f = request.form
        conn = get_db()
        conn.execute('''
            UPDATE trips SET name=?, destination=?, start_date=?,
            end_date=?, status=?, notes=? WHERE id=?
        ''', (f['name'], f['destination'], f['start_date'],
              f['end_date'], f.get('status', 'Planning'), f.get('notes', ''), tid))
        conn.commit()
        conn.close()
        return redirect(url_for('trip_detail', tid=tid))

    return render_template('trip_form.html', trip=trip, action='Edit')


@app.route('/trips/<int:tid>/delete', methods=['POST'])
def trip_delete(tid):
    conn = get_db()
    conn.execute('DELETE FROM trips WHERE id=?', (tid,))
    conn.commit()
    conn.close()
    return redirect(url_for('trips_list'))


# ═══════════════════════════════════════════════
#  TRIP DETAIL  (tabbed: itinerary / accom / transport / packing)
# ═══════════════════════════════════════════════

@app.route('/trips/<int:tid>')
def trip_detail(tid):
    trip = get_trip_or_404(tid)
    if not trip:
        return 'Trip not found', 404

    conn = get_db()

    # Activities grouped by date
    acts_raw = conn.execute(
        'SELECT * FROM activities WHERE trip_id=? ORDER BY day_date, start_time', (tid,)
    ).fetchall()

    # Build ordered dict of date -> [activities]
    from collections import OrderedDict
    itinerary = OrderedDict()
    for a in acts_raw:
        d = a['day_date']
        if d not in itinerary:
            itinerary[d] = []
        itinerary[d].append(dict(a))

    accommodations = conn.execute(
        'SELECT * FROM accommodation WHERE trip_id=? ORDER BY checkin_date', (tid,)
    ).fetchall()

    transports = conn.execute(
        'SELECT * FROM transport WHERE trip_id=? ORDER BY departure_time', (tid,)
    ).fetchall()

    # Packing by category
    pack_raw = conn.execute(
        'SELECT * FROM packing WHERE trip_id=? ORDER BY category, item', (tid,)
    ).fetchall()
    packing = {}
    for item in pack_raw:
        cat = item['category']
        if cat not in packing:
            packing[cat] = []
        packing[cat].append(dict(item))

    total_items  = len(pack_raw)
    packed_items = sum(1 for i in pack_raw if i['packed'])

    conn.close()
    return render_template('trip_detail.html',
        trip=trip,
        itinerary=itinerary,
        accommodations=[dict(a) for a in accommodations],
        transports=[dict(t) for t in transports],
        packing=packing,
        total_items=total_items,
        packed_items=packed_items,
    )


# ═══════════════════════════════════════════════
#  ACTIVITIES
# ═══════════════════════════════════════════════

@app.route('/trips/<int:tid>/activities/add', methods=['POST'])
def activity_add(tid):
    f = request.form
    conn = get_db()
    conn.execute('''
        INSERT INTO activities (trip_id, day_date, title, location, start_time, end_time, notes)
        VALUES (?,?,?,?,?,?,?)
    ''', (tid, f['day_date'], f['title'],
          f.get('location', ''), f.get('start_time', ''),
          f.get('end_time', ''), f.get('notes', '')))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#itinerary')


@app.route('/activities/<int:aid>/delete', methods=['POST'])
def activity_delete(aid):
    conn = get_db()
    row  = conn.execute('SELECT trip_id FROM activities WHERE id=?', (aid,)).fetchone()
    tid  = row['trip_id'] if row else None
    conn.execute('DELETE FROM activities WHERE id=?', (aid,))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#itinerary') if tid else redirect(url_for('trips_list'))


@app.route('/activities/<int:aid>/edit', methods=['GET', 'POST'])
def activity_edit(aid):
    conn = get_db()
    act  = conn.execute('SELECT * FROM activities WHERE id=?', (aid,)).fetchone()
    if not act:
        conn.close()
        return 'Not found', 404
    if request.method == 'POST':
        f = request.form
        conn.execute('''
            UPDATE activities SET day_date=?, title=?, location=?,
            start_time=?, end_time=?, notes=? WHERE id=?
        ''', (f['day_date'], f['title'], f.get('location',''),
              f.get('start_time',''), f.get('end_time',''), f.get('notes',''), aid))
        conn.commit()
        tid = act['trip_id']
        conn.close()
        return redirect(url_for('trip_detail', tid=tid) + '#itinerary')
    conn.close()
    return render_template('activity_form.html', act=dict(act))


# ═══════════════════════════════════════════════
#  ACCOMMODATION
# ═══════════════════════════════════════════════

@app.route('/trips/<int:tid>/accommodation/add', methods=['POST'])
def accommodation_add(tid):
    f = request.form
    conn = get_db()
    conn.execute('''
        INSERT INTO accommodation (trip_id, name, address, checkin_date, checkout_date, booking_ref, notes)
        VALUES (?,?,?,?,?,?,?)
    ''', (tid, f['name'], f.get('address',''),
          f['checkin_date'], f['checkout_date'],
          f.get('booking_ref',''), f.get('notes','')))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#accommodation')


@app.route('/accommodation/<int:aid>/delete', methods=['POST'])
def accommodation_delete(aid):
    conn = get_db()
    row  = conn.execute('SELECT trip_id FROM accommodation WHERE id=?', (aid,)).fetchone()
    tid  = row['trip_id'] if row else None
    conn.execute('DELETE FROM accommodation WHERE id=?', (aid,))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#accommodation') if tid else redirect(url_for('trips_list'))


@app.route('/accommodation/<int:aid>/edit', methods=['GET', 'POST'])
def accommodation_edit(aid):
    conn  = get_db()
    accom = conn.execute('SELECT * FROM accommodation WHERE id=?', (aid,)).fetchone()
    if not accom:
        conn.close()
        return 'Not found', 404
    if request.method == 'POST':
        f = request.form
        conn.execute('''
            UPDATE accommodation SET name=?, address=?, checkin_date=?,
            checkout_date=?, booking_ref=?, notes=? WHERE id=?
        ''', (f['name'], f.get('address',''), f['checkin_date'],
              f['checkout_date'], f.get('booking_ref',''), f.get('notes',''), aid))
        conn.commit()
        tid = accom['trip_id']
        conn.close()
        return redirect(url_for('trip_detail', tid=tid) + '#accommodation')
    conn.close()
    return render_template('accommodation_form.html', accom=dict(accom))


# ═══════════════════════════════════════════════
#  TRANSPORT
# ═══════════════════════════════════════════════

@app.route('/trips/<int:tid>/transport/add', methods=['POST'])
def transport_add(tid):
    f = request.form
    conn = get_db()
    conn.execute('''
        INSERT INTO transport (trip_id, type, from_location, to_location,
                               departure_time, arrival_time, booking_ref, notes)
        VALUES (?,?,?,?,?,?,?,?)
    ''', (tid, f.get('type','Flight'), f['from_location'], f['to_location'],
          f.get('departure_time',''), f.get('arrival_time',''),
          f.get('booking_ref',''), f.get('notes','')))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#transport')


@app.route('/transport/<int:tid>/delete', methods=['POST'])
def transport_delete(tid):
    conn = get_db()
    row  = conn.execute('SELECT trip_id FROM transport WHERE id=?', (tid,)).fetchone()
    trip_id = row['trip_id'] if row else None
    conn.execute('DELETE FROM transport WHERE id=?', (tid,))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=trip_id) + '#transport') if trip_id else redirect(url_for('trips_list'))


@app.route('/transport/<int:tid>/edit', methods=['GET', 'POST'])
def transport_edit(tid):
    conn  = get_db()
    trans = conn.execute('SELECT * FROM transport WHERE id=?', (tid,)).fetchone()
    if not trans:
        conn.close()
        return 'Not found', 404
    if request.method == 'POST':
        f = request.form
        conn.execute('''
            UPDATE transport SET type=?, from_location=?, to_location=?,
            departure_time=?, arrival_time=?, booking_ref=?, notes=? WHERE id=?
        ''', (f.get('type','Flight'), f['from_location'], f['to_location'],
              f.get('departure_time',''), f.get('arrival_time',''),
              f.get('booking_ref',''), f.get('notes',''), tid))
        conn.commit()
        trip_id = trans['trip_id']
        conn.close()
        return redirect(url_for('trip_detail', tid=trip_id) + '#transport')
    conn.close()
    return render_template('transport_form.html', trans=dict(trans))


# ═══════════════════════════════════════════════
#  PACKING CHECKLIST
# ═══════════════════════════════════════════════

@app.route('/trips/<int:tid>/packing/add', methods=['POST'])
def packing_add(tid):
    f = request.form
    conn = get_db()
    conn.execute('''
        INSERT INTO packing (trip_id, item, category)
        VALUES (?,?,?)
    ''', (tid, f['item'], f.get('category', 'General')))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#packing')


@app.route('/packing/<int:pid>/toggle', methods=['POST'])
def packing_toggle(pid):
    """Toggle packed/unpacked. Returns JSON for AJAX."""
    conn = get_db()
    row  = conn.execute('SELECT * FROM packing WHERE id=?', (pid,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'not found'}), 404
    new_val = 0 if row['packed'] else 1
    conn.execute('UPDATE packing SET packed=? WHERE id=?', (new_val, pid))
    conn.commit()
    conn.close()
    return jsonify({'packed': new_val})


@app.route('/packing/<int:pid>/delete', methods=['POST'])
def packing_delete(pid):
    conn = get_db()
    row  = conn.execute('SELECT trip_id FROM packing WHERE id=?', (pid,)).fetchone()
    tid  = row['trip_id'] if row else None
    conn.execute('DELETE FROM packing WHERE id=?', (pid,))
    conn.commit()
    conn.close()
    return redirect(url_for('trip_detail', tid=tid) + '#packing') if tid else redirect(url_for('trips_list'))


# ═══════════════════════════════════════════════
#  API — STATS
# ═══════════════════════════════════════════════

@app.route('/api/stats')
def api_stats():
    conn = get_db()
    stats = {
        'total_trips':       conn.execute('SELECT COUNT(*) FROM trips').fetchone()[0],
        'upcoming_trips':    conn.execute("SELECT COUNT(*) FROM trips WHERE status='Upcoming'").fetchone()[0],
        'completed_trips':   conn.execute("SELECT COUNT(*) FROM trips WHERE status='Completed'").fetchone()[0],
        'total_activities':  conn.execute('SELECT COUNT(*) FROM activities').fetchone()[0],
        'unpacked_items':    conn.execute('SELECT COUNT(*) FROM packing WHERE packed=0').fetchone()[0],
    }
    conn.close()
    return jsonify(stats)


# ═══════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════

if __name__ == '__main__':
    init_db()
    print('✓ TripBoard database ready')
    print('✓ Starting on http://127.0.0.1:5000')
    app.run(debug=True)
