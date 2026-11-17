"""Copy or rehearse restoration of an offline Pathway SQLite store."""
import argparse
from contextlib import closing
from pathlib import Path
import re
import sqlite3
import tempfile


def snapshot(source: Path, destination: Path) -> Path:
    """Write a verified snapshot to a new directory; never overwrite a store."""
    source = source.resolve(strict=True)
    if not source.is_file():
        raise ValueError('Source must be the main progress database file.')
    destination = destination.absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    private = Path(tempfile.mkdtemp(prefix='.pathway-backup-', dir=destination.parent))
    database = private / source.name

    def copy_db(original, target):
        with closing(sqlite3.connect(original.as_uri() + '?mode=ro', uri=True)) as reader:
            with closing(sqlite3.connect(target)) as writer:
                reader.backup(writer)
                if writer.execute('PRAGMA quick_check').fetchone() != ('ok',):
                    raise ValueError(f'Integrity check failed: {original.name}')
        target.chmod(0o600)

    try:
        copy_db(source, database)
        learners = source.with_name(source.stem + '-learners')
        if learners.is_dir():
            child = private / learners.name
            child.mkdir(mode=0o700)
            for original in sorted(learners.iterdir()):
                if re.fullmatch(r'[0-9a-f]{32}\.sqlite3', original.name):
                    copy_db(original, child / original.name)
        # mkdir keeps recovery rehearsal output separate from the live store.
        destination.mkdir(mode=0o700)
        for item in private.iterdir():
            item.rename(destination / item.name)
    finally:
        import shutil
        shutil.rmtree(private)
    return destination / source.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='main progress SQLite file')
    parser.add_argument('destination', type=Path, help='new private directory')
    args = parser.parse_args()
    print(snapshot(args.source, args.destination))


if __name__ == '__main__':
    main()
