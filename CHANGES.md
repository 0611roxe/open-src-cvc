# Changes made in this fork of CVC

## 19/12/2026
- Handle `$fatal;` and `$fatal()` without crashing. All `$fatal` calls now exit with status 1. Normal `$finish` still exits with status 0.
- Resolve escaped dollar signs inside SDF instance and port names while preserving leading escapes.

## 18/12/2026
- Preserve `posedge` and `negedge` when matching SDF timing checks so each edge receives its own limit.
- Keep signed setup and hold limits per instance and check both boundaries of the violation window.
- Drive the optional delayed reference and data signals of `$setuphold` and `$recrem` per instance and edge. Correct recovery and removal port ordering and match conditional three-state paths by polarity.
- Retain earlier transitions inside timing windows with negative limits so a later transition cannot hide a violation in either compiled or interpreted simulation.
- Add the opt-in `+sdfbalance` option for static, scalar SDF `ABSOLUTE` paths. It redistributes negative `INTERCONNECT` and `IOPATH` delays across adjacent arcs and rejects annotation if those arcs lack sufficient delay.
- Honor `timestamp_condition` and `timecheck_condition` alongside `&&&` in `$setuphold` and `$recrem`. Run processes triggered by notifier changes in the same time slot.

## 15/03/2026
- update install receipe, don't install 64b version to `cvc` but to `cvc64`, this better lines up with cocotb makefile expectations

## 13/03/2026
- refactored the `makefile.cvc64` file 
	- used patterns rules to remove the need for manual receipe definitions
	- added automatic receipe dependancy determination using gcc `-MMD` 
	- moved build artifacts to the `build64` directory
- renamed `makedile.cvc64` to `Makefile` assuming most future users will run 64 bit systems by default
- fix compilation on modern gcc versions ( assessed to be broken based of gcc `15.2.1` behavior )
	- explicitly specify `c99` behavior, modern system default used a C version >= `c23` where K&R function pointer style is no longer supported
- fix syscall definition on modern systems
	- `clone` in particular now seem to be defined only behind `__USE_GNU` though `<sched.h>`
- added missing external defintion of `__add_dmpv_chglst_el_sel` in `cvmacros.h`
- update README to markdown, keeping license terms as per license aggreement
- adding install receipe
