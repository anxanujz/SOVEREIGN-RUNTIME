# AntiGem full ARM64 archive inventory and exclusions

The [original upstream archive](https://github.com/antigem/antigem/releases/tag/rootfs-v2) was inspected privately. The complete ZIP was verified and each member was hashed without extracting or executing it. This audit is not permission to redistribute any member.

| Verified classification | Count |
| --- | ---: |
| ZIP members | 26,152 |
| Directory entries | 1,847 |
| Regular files | 22,478 |
| Symbolic links | 1,827 |
| Duplicate names or unsafe member names | 0 |
| Embedded package records | 158 |
| Package ownership lists matched | 157 |
| Unowned regular files under `usr/` | 1,422 |
| Unowned symbolic links under `usr/` | 37 |
| Home members (all outside package ownership) | 991 |
| Links under `usr/` targeting AntiGem’s private app prefix | 55 |
| Home links targeting external storage | 11 |

Full ZIP SHA-256: `1fbf9c908375184a8c33c1ea6defbe9f74291488efee74f2760a08604a6f354b`  
Ordered member audit SHA-256: `cc228edd5d85d759dfa998ed1b6043e0734c7245feeb769f3558b86dd2634250`

Package ownership and a license notice help identify provenance; neither proves the installed bytes match the upstream source or can be republished as an aggregate. The archive contains unowned and vendor executable paths, including `agy` and `claude`, and app-specific configuration and links. Removing `agy` alone cannot clear the remainder. None of the original archive’s files, libraries, configurations, links, or private home paths are copied into the clean rebuild. That rebuild uses its own independently verified upstream sources and implements new links only for its included tools. See [MIRROR_REVIEW.md](MIRROR_REVIEW.md).
