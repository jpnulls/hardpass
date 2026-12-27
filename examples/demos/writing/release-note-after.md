# Tidewatch 2.4: rename one config key before you upgrade

**Rename `interval` to `poll_interval` in your config.** Tidewatch 2.4 refuses to start while the old key is present.

Also in 2.4:

- Faster sync in the project benchmark: 10,000 files sync in 1.2 s, down from 3.1 s in 2.3.
- Symlink loops no longer crash the watcher (#412).

2.4 also includes other bug fixes and stability improvements. See the documentation for more details.
