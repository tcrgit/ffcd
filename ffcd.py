#!/usr/bin/env python3
import os, sys, argparse

# Common OS metadata or other files to skip
IGNORE_LIST = {'.ds_store', '._.ds_store', 'thumbs.db', '._thumbs.db', 'desktop.ini'}

def compare_dirs(d1, d2, mode=None):
    """
    mode: 'bidirectional' (from -f) or 'source_only' (from -s)
    """
    # ensure validity
    for d in [d1, d2]:
        if not os.path.isdir(d):
            raise ValueError(f"not a directory: {d}")

    d1 = os.path.abspath(d1)
    d2 = os.path.abspath(d2)

    # Filter and capture raw file and directory names
    l1_raw = [x for x in os.listdir(d1) if x.casefold() not in IGNORE_LIST]
    l2_raw = [x for x in os.listdir(d2) if x.casefold() not in IGNORE_LIST]

    # Map to full paths and directory status
    # Sorted by casefold so .txt and .TXT align at the same index
    l1 = sorted([(x, os.path.join(d1, x), os.path.isdir(os.path.join(d1, x))) for x in l1_raw], 
                key=lambda i: i[0].casefold())
    l2 = sorted([(x, os.path.join(d2, x), os.path.isdir(os.path.join(d2, x))) for x in l2_raw], 
                key=lambda i: i[0].casefold())

    i1 = i2 = 0
    common_dirs = []

    while i1 < len(l1) and i2 < len(l2):
        name1, path1, is_dir1 = l1[i1]
        name2, path2, is_dir2 = l2[i2]

        if name1.casefold() == name2.casefold():
            if is_dir1 == is_dir2:
                if is_dir1:
                    common_dirs.append((path1, path2))
            else:
                print(f"TYPE MISMATCH: {path1} vs {path2}")
            i1 += 1
            i2 += 1
        elif name1.casefold() < name2.casefold():
            handle_missing(path1, d2, "source", mode)
            i1 += 1
        else:
            handle_missing(path2, d1, "target", mode)
            i2 += 1

    # Cleanup remaining items
    while i1 < len(l1):
        handle_missing(l1[i1][1], d2, "source", mode)
        i1 += 1
    while i2 < len(l2):
        handle_missing(l2[i2][1], d1, "target", mode)
        i2 += 1

    # Recurse
    for sd1, sd2 in common_dirs:
        compare_dirs(sd1, sd2, mode)

def handle_missing(path, dest_parent, side, mode):
    if mode == 'bidirectional':
        print(f"cp {path} {dest_parent}/")
    elif mode == 'source_only' and side == "source":
        # Only print if item is in d1 (source) but missing in d2 (target)
        print(f"cp {path} {dest_parent}/")
    elif mode is None:
        print(f"ONLY IN {side.upper()}: {path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Recursively compare directories by filenames (or dirnames) only.")
    parser.add_argument("dir1", help="Source directory (left)")
    parser.add_argument("dir2", help="Target directory (right)")
    parser.add_argument("-f", action="store_true", help="Print 'cp' commands for bidirectional sync")
    parser.add_argument("-s", action="store_true", help="Print 'cp' commands for source-to-target sync only")
    
    args = parser.parse_args()
    
    # Determine the mode based on flags
    mode = None
    if args.s:
        mode = 'source_only'
    elif args.f:
        mode = 'bidirectional'
    
    try:
        compare_dirs(args.dir1, args.dir2, mode)
    except Exception as e:
        print(f"Error: {e}")

