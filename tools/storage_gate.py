"""Run on the actual cloud volume. Read-only. Exit 2 blocks new production writes."""
import argparse
import shutil

def fits(total, free, peak):
    return total > 0 and 0 <= peak <= free <= total and 10*(free-peak) >= 9*total

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path')
    p.add_argument('--peak-mib', required=True, type=int, help='All concurrent additional writes rounded up')
    args=p.parse_args()
    total,_,free=shutil.disk_usage(args.path)
    peak=args.peak_mib*2**20
    ok=fits(total,free,peak)
    print(f'Free {free/2**30:.3f}/{total/2**30:.3f} GiB ({free/total:.2%}), projected {(free-peak)/total:.2%}')
    print('PASS' if ok else 'HOLD new writes. Recover storage and remeasure.')
    raise SystemExit(0 if ok else 2)
