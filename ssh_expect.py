#!/usr/bin/env python3
"""Simple SSH with password - blocking read approach"""
import os, sys, pty, time

host = sys.argv[1]
password = sys.argv[2]
cmd = sys.argv[3] if len(sys.argv) > 3 else "echo connected"

pid, fd = pty.fork()
if pid == 0:
    os.execvp('ssh', ['ssh', '-o', 'StrictHostKeyChecking=no',
                       '-o', 'UserKnownHostsFile=/dev/null',
                       '-o', 'LogLevel=ERROR',
                       host, cmd])
    os._exit(1)

# Read until password prompt appears
output = b''
password_sent = False
start = time.time()
timeout = 20

while time.time() - start < timeout:
    try:
        data = os.read(fd, 4096)
        if not data:
            break
        output += data
        text = output.decode('utf-8', errors='replace').lower()
        if not password_sent and 'password:' in text:
            os.write(fd, (password + '\n').encode())
            password_sent = True
    except OSError:
        break

# Wait for process to finish
try:
    os.write(fd, '\n'.encode())  # final enter in case
except:
    pass

while time.time() - start < timeout:
    try:
        data = os.read(fd, 4096)
        if not data:
            break
        output += data
    except OSError:
        break

time.sleep(0.5)
try:
    os.waitpid(pid, 0)
except:
    pass

print(output.decode('utf-8', errors='replace'))
