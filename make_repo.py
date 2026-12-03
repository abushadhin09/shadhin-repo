#!/usr/bin/env python3
"""
Termux-এ চালানোর জন্য: এই স্ক্রিপ্ট .deb ফাইল থেকে একটা APT 'Packages' ইনডেক্স বানায়।
dpkg-scanpackages ছাড়াই কাজ করে (শুধু dpkg-deb দরকার, যেটা Termux-এ আগে থেকেই আছে)।

ব্যবহার:  python make_repo.py <repo_folder>
repo_folder/debs/ এর ভেতরে .deb ফাইলগুলো থাকতে হবে।
"""
import sys, os, hashlib, subprocess

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def control_of(path):
    out = subprocess.run(["dpkg-deb", "-f", path], capture_output=True, text=True, check=True)
    return out.stdout.strip()

def main():
    if len(sys.argv) < 2:
        print("ব্যবহার: python make_repo.py <repo_folder>")
        sys.exit(1)
    repo = sys.argv[1]
    debs_dir = os.path.join(repo, "debs")
    if not os.path.isdir(debs_dir):
        print(f"ফোল্ডার নেই: {debs_dir}")
        sys.exit(1)

    entries = []
    for fn in sorted(os.listdir(debs_dir)):
        if not fn.endswith(".deb"):
            continue
        full = os.path.join(debs_dir, fn)
        size = os.path.getsize(full)
        sha = sha256_of(full)
        ctrl = control_of(full)
        entry = ctrl + f"\nFilename: debs/{fn}\nSize: {size}\nSHA256: {sha}\n"
        entries.append(entry)
        print(f"যোগ হলো: {fn}")

    packages_path = os.path.join(repo, "debs", "Packages")
    with open(packages_path, "w") as f:
        f.write("\n".join(entries) + "\n")

    subprocess.run(["gzip", "-kf", packages_path])
    print(f"\nপ্রস্তুত: {packages_path} এবং {packages_path}.gz")
    print(f"মোট প্যাকেজ: {len(entries)}")

if __name__ == "__main__":
    main()
