import re
import smtplib
import os
import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def clean_logic(text):
    """Removes comments and spaces to compare raw code DNA."""
    text = re.sub(r'//.*?\n|/\*.*?\*/', '', text, flags=re.S)
    return re.sub(r'\s+', '', text)

def get_function_data(filename):
    base_path = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_path, filename)
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        pattern = r'(?:void|int|float|double|bool)\s+([\w:]+)\s*\([^)]*\)\s*\{([\s\S]*?)\}'
        matches = re.findall(pattern, content)
        return {name.strip(): clean_logic(body) for name, body in matches if name != 'main'}
    except Exception:
        return {}

def run_project_four():
    print("\n" + "="*65)
    print(" PROJECT-FOUR: PROFESSIONAL SYSTEM AUDIT ".center(65))
    print("="*65)
    
    old_data = get_function_data('old_version.cpp')
    new_data = get_function_data('new_version.cpp')

    old_names, new_names = set(old_data.keys()), set(new_data.keys())
    added_set, removed_set = new_names - old_names, old_names - new_names
    unchanged_set = old_names & new_names

    final_results = []
    c_rename, c_new, c_missing = 0, 0, 0
    c_unchanged = len(unchanged_set)

    current_added = list(added_set)
    current_removed = list(removed_set)
    
    # Logic Matching for Renames
    for name in list(current_added):
        new_dna = new_data[name]
        for old_name in list(current_removed):
            if old_data[old_name] == new_dna:
                final_results.append({
                    'id': f"{old_name} ➔ {name}", 
                    'status': 'RENAME DETECTED', 
                    'color': '#fff3cd', 
                    'text': '#856404'
                })
                current_added.remove(name)
                current_removed.remove(old_name)
                c_rename += 1
                break
    
    for name in unchanged_set:
        final_results.append({'id': name, 'status': 'NO CHANGE', 'color': '#f8f9fa', 'text': '#6c757d'})
    for name in current_added:
        final_results.append({'id': name, 'status': 'NEW ADDITION', 'color': '#d4edda', 'text': '#155724'})
        c_new += 1
    for name in current_removed:
        final_results.append({'id': name, 'status': 'REMOVED', 'color': '#f8d7da', 'text': '#721c24'})
        c_missing += 1

    # --- PART 1: THE LIST ---
    print(f"\n{'FUNCTION NAME':<40} | {'AUDIT STATUS':<20}")
    print("-" * 65)
    for item in final_results:
        symbol = "•"
        if "➔" in item['id']: symbol = "➔"
        elif "NEW" in item['status']: symbol = "+"
        elif "REMOVED" in item['status']: symbol = "-"
        print(f"{symbol} {item['id']:<38} | {item['status']:<20}")
    
    # --- PART 2: THE SUMMARY ---
    print("\n" + "-"*65)
    print(" SUMMARY OF CHANGES ".center(65))
    print("-" * 65)
    print(f" [+] New things added:          {c_new}")
    print(f" [➔] Total Renames found:       {c_rename}")
    print(f" [-] Things removed:            {c_missing}")
    print(f" [•] No change:                 {c_unchanged}")
    print("-" * 65)
    print(f" Total count Before (Old):      {len(old_data)}")
    print(f" Total count After (New):       {len(new_data)}")
    
    net_diff = len(new_data) - len(old_data)
    diff_label = f"+{net_diff}" if net_diff >= 0 else f"{net_diff}"
    print(f" Final difference:              {diff_label} Functions")
    print("="*65)

    # --- PART 3: EMAIL LOGIC ---
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = "".join([f"<tr style='background-color: {i['color']};'><td style='padding: 12px; border: 1px solid #dee2e6;'>{i['id']}</td><td style='padding: 12px; border: 1px solid #dee2e6; color: {i['text']}; font-weight: bold;'>{i['status']}</td></tr>" for i in final_results])

    html_email = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #0056b3;">Project-Four Audit Report</h2>
        <p>Scan performed: {timestamp}</p>
        <table style="border-collapse: collapse; width: 100%; border: 1px solid #dee2e6;">
            <tr style="background-color: #007bff; color: white;">
                <th style="padding: 12px; text-align: left;">Function Identity</th>
                <th style="padding: 12px; text-align: left;">Audit Status</th>
            </tr>
            {rows}
        </table>
    </body>
    </html>
    """

    sender_email, receiver_email, app_password = "raghavshetty455@gmail.com", "rsangha254@gmail.com", "shzs zfut djpx liuw"
    msg = MIMEMultipart()
    msg['From'], msg['To'], msg['Subject'] = sender_email, receiver_email, f"Project-Four Audit | {timestamp}"
    msg.attach(MIMEText(html_email, 'html'))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.send_message(msg)
        print(f"SUCCESS: Audit Report sent to {receiver_email}\n")
    except:
        print("!! ALERT: Email failed to send.\n")

if __name__ == "__main__":
    run_project_four()