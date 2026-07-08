from threading import Thread
from time import sleep


def run_in_background(fn, *args, **kwargs):
    thr = Thread(target=fn, args=args, kwargs=kwargs, daemon=True)
    thr.start()
    return thr


def dummy_email_sender():
    while True:
        # placeholder for polling an email queue
        sleep(60)
