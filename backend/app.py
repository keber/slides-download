import os
import tempfile
import shutil
import subprocess
import uuid
import logging
from flask import Flask, request, send_file, jsonify

app = Flask(__name__)

# We will invoke the existing bash script `download_slide.sh` from a temp working directory.
# Ensure that the repository root (parent of backend/) contains the script.
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SCRIPT_NAME = 'download_slide.sh'

@app.route('/convert', methods=['POST'])
def convert():
    data = request.get_json(force=True)
    if not data or 'url' not in data:
        app.logger.error("Missing 'url' in request data")
        return jsonify({'error':'missing url'}), 400
    url = data['url']
    filename = data.get('filename','presentation')
    # sanitize filename
    safe_name = ''.join(c for c in filename if c not in '/\\|').strip() or str(uuid.uuid4())

    workdir = tempfile.mkdtemp(prefix='slides_')
    try:
        script_src = os.path.join(REPO_ROOT, SCRIPT_NAME)
        if not os.path.exists(script_src):
            app.logger.error(f"Script not found: {SCRIPT_NAME}")
            return jsonify({'error': f'script not found: {SCRIPT_NAME}'}), 500
        shutil.copy(script_src, workdir)
        # also copy helper python scripts if needed
        for helper in ('test_v2.py','svg2pdf.py'):
            hp = os.path.join(REPO_ROOT, helper)
            if os.path.exists(hp): shutil.copy(hp, workdir)
        sh_path = os.path.join(workdir, SCRIPT_NAME)
        os.chmod(sh_path, 0o755)

        cmd = ['bash', './' + SCRIPT_NAME, url, safe_name]
        # Run with a timeout
        app.logger.info(f"Running script: {' '.join(cmd)} in {workdir}")
        proc = subprocess.run(cmd, cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=300)
        if proc.returncode != 0:
            app.logger.error(f"Script failed: stdout:{proc.stdout}, stderr:{proc.stderr}")
            return jsonify({'error':'script failed','stdout':proc.stdout,'stderr':proc.stderr}), 500

        out_pdf = os.path.join(workdir, f"{safe_name}.pdf")
        if not os.path.exists(out_pdf):
            # find any pdf generated
            found = [f for f in os.listdir(workdir) if f.lower().endswith('.pdf')]
            if not found:
                app.logger.error(f"No PDF produced: stdout:{proc.stdout}, stderr:{proc.stderr}")
                return jsonify({'error':'no pdf produced','stdout':proc.stdout,'stderr':proc.stderr}), 500
            out_pdf = os.path.join(workdir, found[0])

        return send_file(out_pdf, as_attachment=True, download_name=f"{safe_name}.pdf")
    except subprocess.TimeoutExpired:
        app.logger.error("Script timed out")
        return jsonify({'error':'timeout'}), 504
    except Exception as e:
        app.logger.error(f"Exception during conversion: {str(e)}")
        return jsonify({'error':'exception','message': str(e)}), 500
    finally:
        try:
            shutil.rmtree(workdir)
        except Exception:
            pass

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
