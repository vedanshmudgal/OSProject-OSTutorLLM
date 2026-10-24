# OS Lab Solutions

## Lab: fork and wait in C
The program calls pid = fork(). If pid < 0 it prints an error. If pid == 0 it is the child and prints its PID using getpid() and its parent's PID using getppid(). Otherwise it is the parent, which calls wait(NULL) to wait for the child and then prints that the child has finished. Calling fork() n times in a row creates 2^n processes in total including the original, so 2^n - 1 child processes.

## Lab: Pipe between Parent and Child
Create int fd[2] and call pipe(fd) before fork(). The parent closes fd[0] and writes a message into fd[1]. The child closes fd[1] and reads from fd[0]. Data flows in one direction through the pipe, and each process closes the end it does not use so that read() can detect end-of-file.

## Lab: Implementing Round Robin in C
Store burst times in an array and keep a remaining-time array. Loop over the processes repeatedly; if remaining time is greater than the quantum, add the quantum to the current time and subtract it from the remaining time; otherwise add the remaining time to the current time, set the waiting time as current time minus burst time and mark the process as done. Repeat until all processes are done, then compute average waiting and turnaround time.

## Lab: Producer-Consumer with POSIX Threads
Use pthread_create to start producer and consumer threads, sem_init to initialize the semaphores empty (buffer size) and full (0), and a pthread_mutex_t for the buffer. The producer calls sem_wait(&empty), pthread_mutex_lock, inserts an item, pthread_mutex_unlock and sem_post(&full). The consumer does the reverse. Compile with gcc prog.c -lpthread.

## Lab: Banker's Algorithm in C
Read n processes and m resources, the Allocation and Max matrices and the Available vector. Compute Need = Max - Allocation. Run the safety algorithm with a Work vector and Finish array, printing the safe sequence if one exists, otherwise print that the system is unsafe.
