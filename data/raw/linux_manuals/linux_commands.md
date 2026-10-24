# Linux Commands for OS Lab

## Process Commands
ps shows a snapshot of current processes; ps -ef or ps aux lists all processes with PID, PPID, CPU and memory usage. top and htop show processes in real time. kill PID sends SIGTERM to a process; kill -9 PID sends SIGKILL, which cannot be caught or ignored. nice -n 10 command starts a command with a lower priority, and renice changes the priority of a running process. Nice values range from -20 (highest priority) to 19 (lowest).

## File and Permission Commands
ls -l lists files with permissions, link count, owner, group, size and modification time. chmod changes permissions: chmod 755 file gives rwx to the owner and r-x to group and others (r=4, w=2, x=1). chown changes the owner. ln creates a hard link and ln -s creates a symbolic link. stat file shows the inode number and other inode metadata.

## Memory and System Information
free -h shows total, used and free RAM and swap. vmstat reports virtual memory statistics including page-ins, page-outs and context switches. cat /proc/meminfo and cat /proc/cpuinfo show memory and CPU details. The /proc/PID directory contains information about a running process, for example /proc/PID/status and /proc/PID/maps.

## Shell Scripting Basics
A shell script starts with the shebang line #!/bin/bash. Variables are assigned without spaces (x=5) and read with $x. Command-line arguments are $1, $2 and so on, $# is the number of arguments and $? is the exit status of the last command. Conditions use if [ condition ]; then ... fi, and loops use for i in 1 2 3; do ... done or while [ condition ]; do ... done.

## System Calls Seen in the Lab
fork() creates a process, exec family functions load a new program, wait() and waitpid() wait for a child, exit() terminates a process, getpid() and getppid() return the process and parent IDs, pipe() creates a pipe with two file descriptors (fd[0] for reading and fd[1] for writing), and open(), read(), write() and close() perform file I/O using file descriptors.
