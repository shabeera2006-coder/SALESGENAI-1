# SalesGenAI/app.py
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'salesgenai_super_secret_key_production'

def get_db_connection():
    conn = sqlite3.connect('sales.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()
        
        if user:
            session['logged_in'] = True
            session['name'] = user['name']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    
    stats = {
        'total_companies': conn.execute('SELECT COUNT(*) FROM companies').fetchone()[0],
        'total_contacts': conn.execute('SELECT COUNT(*) FROM contacts').fetchone()[0],
        'total_leads': conn.execute('SELECT COUNT(*) FROM leads').fetchone()[0],
        'total_activities': conn.execute('SELECT COUNT(*) FROM activities').fetchone()[0],
        'revenue': conn.execute("SELECT SUM(value) FROM leads WHERE stage='Closed Won'").fetchone()[0] or 0
    }
    
    leads = conn.execute('SELECT * FROM leads').fetchall()
    stats['hot_leads'] = sum(1 for l in leads if l['score'] >= 80)
    stats['warm_leads'] = sum(1 for l in leads if 50 <= l['score'] < 80)
    stats['cold_leads'] = sum(1 for l in leads if l['score'] < 50)
    
    recent_activities = conn.execute('''
        SELECT a.type, a.description, a.date, l.title, c.name as company_name 
        FROM activities a 
        JOIN leads l ON a.lead_id = l.id 
        JOIN companies c ON l.company_id = c.id 
        ORDER BY a.date DESC LIMIT 5
    ''').fetchall()
    
    top_companies = conn.execute('''
        SELECT c.id, c.name, SUM(l.value) as total_value 
        FROM companies c 
        LEFT JOIN leads l ON c.id = l.company_id 
        GROUP BY c.id ORDER BY total_value DESC LIMIT 5
    ''').fetchall()
    
    conn.close()
    return render_template('dashboard.html', stats=stats, activities=recent_activities, top_companies=top_companies)

@app.route('/companies')
def companies():
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    companies = conn.execute('SELECT * FROM companies').fetchall()
    conn.close()
    return render_template('companies.html', companies=companies)

@app.route('/company/<int:id>')
def company_details(id):
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    company = conn.execute('SELECT * FROM companies WHERE id = ?', (id,)).fetchone()
    contacts = conn.execute('SELECT * FROM contacts WHERE company_id = ?', (id,)).fetchall()
    leads = conn.execute('SELECT * FROM leads WHERE company_id = ?', (id,)).fetchall()
    
    lead_ids = [str(l['id']) for l in leads]
    activities = []
    if lead_ids:
        query = f"SELECT * FROM activities WHERE lead_id IN ({','.join(lead_ids)}) ORDER BY date DESC"
        activities = conn.execute(query).fetchall()
        
    analysis = conn.execute('SELECT * FROM company_analysis WHERE company_id = ?', (id,)).fetchone()
    conn.close()
    
    avg_score = sum(l['score'] for l in leads) / len(leads) if leads else 0
    pipeline_value = sum(l['value'] for l in leads if l['stage'] != 'Closed Lost')
    
    return render_template('company_details.html', company=company, contacts=contacts, 
                           leads=leads, activities=activities, analysis=analysis, 
                           avg_score=int(avg_score), pipeline_value=pipeline_value)

@app.route('/add_company', methods=['POST'])
def add_company():
    conn = get_db_connection()

    conn.execute("""
        INSERT INTO companies
        (name, industry, website, revenue, employees, location, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        request.form['name'],
        request.form['industry'],
        request.form['website'],
        request.form['revenue'],
        request.form['employees'],
        request.form['location'],
        'Active'
    ))

    conn.commit()
    conn.close()

    return redirect(url_for('companies'))
@app.route('/contacts')
def contacts():
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    contacts = conn.execute('''
        SELECT c.*, comp.name as company_name 
        FROM contacts c JOIN companies comp ON c.company_id = comp.id
    ''').fetchall()
    conn.close()
    return render_template('contacts.html', contacts=contacts)

@app.route('/leads')
def leads():
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    leads = conn.execute('''
        SELECT l.*, comp.name as company_name 
        FROM leads l JOIN companies comp ON l.company_id = comp.id
    ''').fetchall()
    conn.close()
    return render_template('leads.html', leads=leads)

@app.route('/activities')
def activities():
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    activities = conn.execute('''
        SELECT a.*, l.title as lead_title, comp.name as company_name 
        FROM activities a 
        JOIN leads l ON a.lead_id = l.id 
        JOIN companies comp ON l.company_id = comp.id
        ORDER BY a.date DESC
    ''').fetchall()
    conn.close()
    return render_template('activities.html', activities=activities)

@app.route('/ai_analysis')
def ai_analysis():
    if not session.get('logged_in'): return redirect(url_for('login'))
    return render_template('ai_analysis.html')

@app.route('/reports')
def reports():
    if not session.get('logged_in'): return redirect(url_for('login'))
    return render_template('reports.html')

@app.route('/settings')
def settings():
    if not session.get('logged_in'): return redirect(url_for('login'))
    return render_template('settings.html')

if __name__ == '__main__':
    app.run(debug=True)