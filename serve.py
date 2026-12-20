from pathlib import Path
import os,subprocess
os.environ['MLFLOW_TRACKING_URI']='sqlite:///lab.db'
subprocess.run(['mlflow','models','serve','-m',Path('winner.txt').read_text().strip(),'--env-manager','local','--host','127.0.0.1','--port','5051'],check=True)
