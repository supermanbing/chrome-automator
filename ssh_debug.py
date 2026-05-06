#!/usr/bin/env python3
"""Debug SSH - just capture first 10 seconds of output"""
import os, sys, pty, time

host = sys.argv[1]
password = sys.argv[2]

pid, fd = pty.fork()
if pid == 0:
    os.execvp('ssh', ['ssh', '-o', 'StrictHostKeyChecking=no',
                       '-o', 'UserKnownHostsFile=/dev/null',
                       '-v', host, "echo connected"])
    os._exit(1)

output = b''
start = time.time()
password_sent = False

while time.time() - start < 15:
    try:
        data = os.read(fd, 4096)
        if not data:
            break
        output += data
        text = data.decode('utf-8', errors='replace')
        sys.stdout.write(text)
        sys.stdout.flush()
        
        if not password_sent and ('password' in text.lower()):
            os.write(fd, (password + '\n').encode())
            password_sent = True
            sys.stdout.write('\n[PASSWORD SENT]\n')
            sys.stdout.flush()
    except OSError:
        break

time.sleep(1)
try:
    os.waitpid(pid, os.WNOHANG)
except:
    pass

sys.stdout.write(f'\n[TOTAL OUTPUT: {len(output)} bytes]\n')
sys.stdout.write(f'[PASSWORD SENT: {password_sent}]\n')
