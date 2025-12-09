import ftplib
import os
from datetime import datetime

# OTP info from user history
FTP_HOST = "sajucbt.dothome.co.kr"
FTP_USER = "sajucbt"
FTP_PASS = "rkdaltnr77!@"

LOCAL_FILE = "dothome_redirect.html"
REMOTE_DIR = "html"
REMOTE_FILE = "index.html"

def deploy_to_dothome():
    try:
        print(f"Connecting to {FTP_HOST}...")
        ftp = ftplib.FTP(FTP_HOST)
        ftp.login(FTP_USER, FTP_PASS)
        print("Login successful.")

        # Change to html directory
        if REMOTE_DIR in ftp.nlst():
            ftp.cwd(REMOTE_DIR)
            print(f"Changed directory to {REMOTE_DIR}")
        
        # Check if index.html exists and backup
        files = ftp.nlst()
        if REMOTE_FILE in files:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"index_backup_{timestamp}.html"
            print(f"Backing up existing {REMOTE_FILE} to {backup_name}...")
            ftp.rename(REMOTE_FILE, backup_name)
        
        # Upload new file
        print(f"Uploading {LOCAL_FILE} as {REMOTE_FILE}...")
        with open(LOCAL_FILE, "rb") as f:
            ftp.storbinary(f"STOR {REMOTE_FILE}", f)
            
        print("Upload complete!")
        ftp.quit()
        return True
    except Exception as e:
        print(f"FTP Error: {e}")
        return False

if __name__ == "__main__":
    deploy_to_dothome()
