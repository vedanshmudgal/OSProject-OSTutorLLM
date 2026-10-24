OS Course Notes - Unit 7 - Page 1
# File Systems

## File Concept and Attributes
A file is a named collection of related information stored on secondary storage. File attributes include name, identifier, type, location, size, protection and timestamps. Basic file operations are create, open, read, write, reposition (seek), delete and truncate. The OS keeps an open-file table with a file pointer, open count and access rights.

## Directory Structures
Directory structures include single-level, two-level (one directory per user), tree-structured, acyclic-graph (allows shared subdirectories and files through links) and general graph directories. Hard links point directly to the same inode; soft (symbolic) links store a path name to another file.

## Allocation Methods
Contiguous allocation stores a file in consecutive blocks; it supports fast sequential and direct access but has external fragmentation and files are hard to grow. Linked allocation stores each file as a linked list of blocks scattered on disk; there is no external fragmentation but direct access is slow and a broken pointer loses data. The File Allocation Table (FAT) is a variation of linked allocation that keeps the links in a table at the start of the volume. Indexed allocation keeps all block pointers in an index block, supporting direct access without external fragmentation at the cost of index-block overhead.

OS Course Notes - Unit 7 - Page 2
## Inode
In UNIX each file is described by an inode that stores metadata (owner, permissions, size, timestamps, link count) and block pointers: 12 direct pointers, one single indirect, one double indirect and one triple indirect pointer. The file name is not stored in the inode; it is stored in the directory entry that maps names to inode numbers.

## Free-Space Management
Free space can be tracked with a bit vector (bitmap), a linked list of free blocks, grouping or counting. A bit vector is simple and makes it easy to find contiguous free blocks but needs extra memory for large disks.

## Journaling
A journaling (log-structured) file system writes metadata updates to a log before applying them. After a crash the log is replayed so the file system stays consistent without a full scan. ext4 and NTFS are journaling file systems.

# Disk Scheduling

## Disk Scheduling Algorithms
Disk scheduling decides the order of pending disk I/O requests to reduce seek time. FCFS serves requests in arrival order. SSTF (Shortest Seek Time First) chooses the request closest to the current head position but can starve far requests. SCAN (elevator) moves the head from one end to the other serving requests, then reverses. C-SCAN moves in one direction and returns to the beginning without serving, giving more uniform wait time. LOOK and C-LOOK are versions of SCAN and C-SCAN that only go as far as the last request in each direction.
