"""Start the Land Acquisition Monitoring Agent.

    python run.py            # http://localhost:5000
    python run.py --reset    # delete the database and re-create sample data
"""
import argparse
import os
import shutil

from app.config import Config

parser = argparse.ArgumentParser()
parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 5000)))
parser.add_argument("--reset", action="store_true", help="wipe data/ and reload sample data")
args = parser.parse_args()

if args.reset:
    for p in (Config.DB_PATH, Config.DB_PATH.with_suffix(".db-wal"), Config.DB_PATH.with_suffix(".db-shm")):
        if p.exists():
            p.unlink()
    if Config.UPLOAD_DIR.exists():
        shutil.rmtree(Config.UPLOAD_DIR)
    print("Data reset. Sample data will be re-created.")

from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    print(f"\n  Land Acquisition Monitoring Agent running at http://{args.host}:{args.port}\n"
          f"  Sign in as admin / demo123 (see README for other demo users)\n")
    app.run(host=args.host, port=args.port, debug=False, threaded=True)
