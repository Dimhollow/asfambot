from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from datetime import datetime
import threading
import time
from config_manager import ConfigManager
from excel_processor import ExcelProcessor
from asfam_automation import AsFamAutomation
import logging

# Set Swiss German locale for the entire application
os.environ['LANG'] = 'de_CH.UTF-8'
os.environ['LANGUAGE'] = 'de_CH:de:en'
os.environ['LC_ALL'] = 'de_CH.UTF-8'
os.environ['TZ'] = 'Europe/Zurich'

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variables for automation status
automation_status = {
    'running': False,
    'scheduled': False,
    'scheduled_time': None,
    'last_run': None,
    'status_message': 'Ready',
    'progress': [],
    'excel_file': None
}

scheduler_thread = None
automation_lock = threading.Lock()

def run_automation_task():
    """Run the automation in a separate thread"""
    global automation_status
    
    try:
        with automation_lock:
            automation_status['running'] = True
            automation_status['status_message'] = 'Running automation...'
            automation_status['progress'] = []
        
        # Load configuration
        config = ConfigManager()
        
        if not config.is_configured():
            automation_status['status_message'] = 'Configuration incomplete'
            automation_status['running'] = False
            return
        
        # Load Excel data
        processor = ExcelProcessor()
        
        excel_path = automation_status.get('excel_file')
        if not excel_path or not os.path.exists(excel_path):
            automation_status['status_message'] = 'No Excel file uploaded'
            automation_status['running'] = False
            return
        
        if not processor.load_excel_file(excel_path):
            automation_status['status_message'] = 'Failed to load Excel file'
            automation_status['running'] = False
            return
        
        # Validate data
        validation = processor.validate_data()
        if not validation['valid']:
            automation_status['status_message'] = 'Data validation failed'
            automation_status['running'] = False
            return
        
        # Get month/year
        year, month = processor.get_month_year()
        
        # Initialize automation
        automation = AsFamAutomation(config)
        automation.setup_driver()
        
        # Process tariffs B/C together (they share the same form)
        automation_status['progress'].append('Processing Tariff B/C patients...')
        
        tariff_b_patients = processor.get_patients_by_tariff('b')
        tariff_c_patients = processor.get_patients_by_tariff('c')
        
        # Merge B and C patients together (they can be entered on the same line)
        merged_bc_patients = {}
        
        # Add all B patients
        for patient in tariff_b_patients:
            key = f"{patient['name']}_{patient['patient_number']}"
            merged_bc_patients[key] = patient.copy()
        
        # Merge C patients with B patients
        for patient in tariff_c_patients:
            key = f"{patient['name']}_{patient['patient_number']}"
            if key in merged_bc_patients:
                # Patient has both B and C - merge the daily data
                for day_key, value in patient.items():
                    if day_key.startswith('day_'):
                        # Keep both B and C data, the enter_daily_data function will handle both tariffs
                        # We need to create a combined patient entry with both tariffs
                        pass
                # Add C tariff info to the existing patient
                merged_bc_patients[key]['tariff_c'] = patient['tariff']
                merged_bc_patients[key]['tariff_c_data'] = {k: v for k, v in patient.items() if k.startswith('day_')}
            else:
                # Patient only has C
                merged_bc_patients[key] = patient.copy()
        
        bc_patients_list = list(merged_bc_patients.values())
        
        if bc_patients_list:
            user_creds_bc = config.get_user_creds_bc()
            automation_status['progress'].append(f'Processing {len(bc_patients_list)} Tariff B/C patients...')
            automation.process_tariff_group(bc_patients_list, user_creds_bc, year, month)
            
            # Logout before switching users
            automation_status['progress'].append('Logging out...')
            automation.logout()
            time.sleep(3)
        
        # Process tariff A
        tariff_a_patients = processor.get_patients_by_tariff('a')
        if tariff_a_patients:
            automation_status['progress'].append(f'Processing {len(tariff_a_patients)} Tariff A patients...')
            user_creds_a = config.get_user_creds_a()
            automation.process_tariff_group(tariff_a_patients, user_creds_a, year, month)
        
        automation.close()
        
        automation_status['status_message'] = 'Automation completed successfully!'
        automation_status['progress'].append('✅ Automation completed!')
        automation_status['last_run'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
    except Exception as e:
        automation_status['status_message'] = f'Error: {str(e)}'
        automation_status['progress'].append(f'❌ Error: {str(e)}')
        logging.error(f"Automation error: {e}")
    finally:
        automation_status['running'] = False
        automation_status['scheduled'] = False

def scheduler_task():
    """Background thread to check for scheduled runs"""
    global automation_status
    
    while True:
        time.sleep(30)  # Check every 30 seconds
        
        if automation_status['scheduled'] and automation_status['scheduled_time']:
            scheduled_time = datetime.strptime(automation_status['scheduled_time'], '%Y-%m-%d %H:%M')
            current_time = datetime.now()
            
            # Check if it's time to run (within 1 minute window)
            if scheduled_time <= current_time and (current_time - scheduled_time).total_seconds() < 60:
                if not automation_status['running']:
                    automation_status['progress'].append(f'⏰ Starting scheduled run at {current_time.strftime("%Y-%m-%d %H:%M")}')
                    threading.Thread(target=run_automation_task, daemon=True).start()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    config = ConfigManager()
    user_a_creds = config.config.get('user_creds_a', {})
    user_bc_creds = config.config.get('user_creds_bc', {})
    
    return jsonify({
        'website_url': config.config.get('website_url', ''),
        'user_a': user_a_creds.get('username', ''),
        'user_a_password': user_a_creds.get('password', ''),
        'user_bc': user_bc_creds.get('username', ''),
        'user_bc_password': user_bc_creds.get('password', ''),
        'is_configured': config.is_configured()
    })

@app.route('/api/config', methods=['POST'])
def save_config():
    """Save configuration"""
    try:
        data = request.json
        config = ConfigManager()
        
        # Update website URL
        config.set_website_url(data.get('website_url', ''))
        
        # Update user A credentials (only update password if provided)
        user_a_username = data.get('user_a_username', '')
        user_a_password = data.get('user_a_password', '')
        if user_a_username:
            # If password is empty, keep the existing one
            if not user_a_password:
                existing_creds = config.get_user_creds_a()
                user_a_password = existing_creds.get('password', '')
            config.set_user_creds_a(user_a_username, user_a_password)
        
        # Update user BC credentials (only update password if provided)
        user_bc_username = data.get('user_bc_username', '')
        user_bc_password = data.get('user_bc_password', '')
        if user_bc_username:
            # If password is empty, keep the existing one
            if not user_bc_password:
                existing_creds = config.get_user_creds_bc()
                user_bc_password = existing_creds.get('password', '')
            config.set_user_creds_bc(user_bc_username, user_bc_password)
        
        config.save_config()
        
        return jsonify({'success': True, 'message': 'Configuration saved successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload Excel file"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        if not file.filename.endswith('.xlsx'):
            return jsonify({'success': False, 'message': 'Only .xlsx files are allowed'}), 400
        
        # Save file
        filename = f"excel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Update automation status
        automation_status['excel_file'] = filepath
        
        return jsonify({'success': True, 'message': 'File uploaded successfully', 'filename': filename})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/run', methods=['POST'])
def run_now():
    """Run automation now"""
    if automation_status['running']:
        return jsonify({'success': False, 'message': 'Automation is already running'}), 400
    
    if not automation_status.get('excel_file'):
        return jsonify({'success': False, 'message': 'Please upload an Excel file first'}), 400
    
    # Clear previous progress
    automation_status['progress'] = []
    automation_status['scheduled'] = False
    automation_status['scheduled_time'] = None
    
    # Start automation in background thread
    threading.Thread(target=run_automation_task, daemon=True).start()
    
    return jsonify({'success': True, 'message': 'Automation started'})

@app.route('/api/schedule', methods=['POST'])
def schedule_run():
    """Schedule automation for later"""
    try:
        data = request.json
        scheduled_time_str = data.get('scheduled_time')
        
        if not scheduled_time_str:
            return jsonify({'success': False, 'message': 'No scheduled time provided'}), 400
        
        if not automation_status.get('excel_file'):
            return jsonify({'success': False, 'message': 'Please upload an Excel file first'}), 400
        
        # Validate time format
        try:
            scheduled_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M')
            if scheduled_time <= datetime.now():
                return jsonify({'success': False, 'message': 'Scheduled time must be in the future'}), 400
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid time format'}), 400
        
        automation_status['scheduled'] = True
        automation_status['scheduled_time'] = scheduled_time_str
        automation_status['progress'] = [f'⏰ Scheduled for {scheduled_time_str}']
        
        return jsonify({'success': True, 'message': f'Automation scheduled for {scheduled_time_str}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get automation status"""
    return jsonify(automation_status)

@app.route('/api/cancel', methods=['POST'])
def cancel_scheduled():
    """Cancel scheduled run"""
    automation_status['scheduled'] = False
    automation_status['scheduled_time'] = None
    return jsonify({'success': True, 'message': 'Scheduled run cancelled'})

if __name__ == '__main__':
    # Start scheduler thread
    scheduler_thread = threading.Thread(target=scheduler_task, daemon=True)
    scheduler_thread.start()

    # Production mode: bind to localhost only, nginx will proxy
    # Use debug=False for production
    app.run(debug=False, host='127.0.0.1', port=5000)
