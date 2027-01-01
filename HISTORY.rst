=======
History
=======

2027.1.1 -- Bugfix: crystals were distorted when optimizing the cell
    * When MOPAC optimizes the cell of a crystal, as it does by default, it can turn the
      cell as well as change its shape. SEAMM keeps cells in a standard orientation, but
      stored the atoms as MOPAC left them, so that they did not fit the cell: molecules
      on the edges of the cell were too close together or even cut in two. How wrong the
      structure was depends on how far the cell turned, which is largest when the
      starting structure is far from the optimized one. The atoms are now turned with
      the cell, and so are the gradients and stress.
    * The energies, lengths and angles of the cell, volumes and densities were correct, as
      were optimizations of molecules, and of crystals with the cell or its angles fixed.

2026.12.30 -- Bugfix: the MDI engine's version of MOPAC, and pint 0.26
    * Steps that drive MOPAC over MDI, such as LAMMPS, started its engine with a Python
      found beforehand by the name of the conda environment. On a cluster that unpacks
      its conda environments on the node, this could be the Python of an older
      environment of the same name on the shared file system, with its own version of
      MOPAC. The engine now runs with the Python of the environment it is started in.
      MOPAC run directly, by the MOPAC step, was not affected.
    * The conda environment that SEAMM installs for MOPAC now needs pint before 0.26. In an
      environment newly made since that version, the MDI engine failed as it started,
      with "RecursionError: maximum recursion depth exceeded".

2026.12.29 -- MOPAC 23.3.0
    * The conda environment that SEAMM installs for MOPAC now needs MOPAC 23.3.0 or later.
      Some results differ from earlier versions, mainly for periodic systems, and also
      for PM7 and for hydrogen bonds, so do not mix energies from 23.3 and earlier in one
      comparison. See https://github.com/openmopac/mopac/releases/tag/v23.3.0.
    * Bugfix: with MOPAC 23.3.0 the Lewis Structure step lost the connectivity of systems
      with more than 100 atoms, because MOPAC shortens its output for them, and left the
      bonds unset without an error. It now asks MOPAC for the full output. The results
      are the same with MOPAC 23.2 and 23.3.
    * The output of the MOPAC and Lewis Structure steps gives the version of MOPAC that
      did the calculation.
    * MOPAC's release paper (J. Open Source Softw. 2026, 11, 8025) is cited, as MOPAC
      asks, along with the version used. Before, version 22.0.4 was always cited.

2026.12.22 -- TCP_NODELAY for the MDI engine
    * The MOPAC MDI engine sets TCP_NODELAY on its connection to SEAMM. MDI writes each
      message as a header and then a body, so on Linux every command and its reply
      waited ~82 ms for delayed acknowledgements, far longer than a MOPAC energy of a
      small molecule; with seamm-mdi 2026.12.22 setting it on the driver's end, a
      round trip takes 0.04 ms. SEAMM_MDI_NODELAY=0 turns it off.

2026.11.26 -- Bugfix: the MDI engine ignored SEAMM's conda wrapper
    * The MOPAC MDI engine was launched with the conda named in mopac.ini, while
      SEAMM's local executor prefers CONDA_EXE. On clusters CONDA_EXE is SEAMM's
      wrapper that unpacks an environment kept as an archive onto the node, so the
      engine could only use an environment shared on the file system (xtb-step's twin
      of this launch failed on ARC with an archive-only environment). The engine now
      uses the same conda as the executor: CONDA_EXE, else the ini's.

2026.11.25 -- Bugfix: the MDI engine is reported as single-threaded
    * The MOPAC step now declares that its MDI engine runs on one thread, so the
      output says "runs on 1 core (it is single-threaded)" rather than the job's
      cores. Needs seamm-exec 2026.11.25.2 for the message; nothing changes in how
      MOPAC runs.

2026.11.23 -- Bugfix: a failed MOPAC calculation is reported as an error
    * When MOPAC stopped on an error, the calculation's results were skipped silently
      and the step carried on, so a job or loop could finish without the results. A
      calculation that wrote no heat of formation, or is missing from mopac.aux, now
      stops the step with an error that names the directory and quotes MOPAC's error
      lines.
    * When MOPAC could not be run at all, the step returned nothing, which ended a
      Loop quietly; it now raises an error, and the Loop counts the iteration as
      failed.

2026.11.15 --Bugfix: Lewis structures could add bonds between distant atoms
    * MOPAC's Lewis structure bonds the two oxygens of nitro and nitrate groups (2.15
      Å apart), and with "Use bonds" the step put that O-O bond into the
      configuration. Now, if any bond is longer than 1.3 times the sum of the atoms'
      covalent radii, the configuration's bonds are left unchanged and a warning
      lists the bonds.

2026.11.13.1 -- Bugfix: wrong energies from the MDI engine for some molecules
    * MOPAC's library, which the MDI engine used, runs every SCF with PULAY, and for
      some molecules that converges to a solution far above the right one: PM6-ORG
      penta-1,2,3-triene 449.9 instead of 421.5 kJ/mol, and the PM7 S2 triplet up to
      600 kJ/mol too high at some bond lengths, which also sent optimizations along
      the wrong energy surface. For molecules the engine now has the MOPAC program do
      each calculation, with MOPAC's default SCF, so its energies are those of a MOPAC
      calculation of the same structure; for small molecules it is as fast.
      Periodic structures and MOZYME still use the library.

2026.11.13 -- Bugfix: the MDI engine no longer dies on open-shell structures
    * MOPAC 23.2.5's library aborts at random in some calculations of open-shell
      structures (an odd number of electrons, or a multiplicity above 1), which
      stopped the MDI engine and the step with "MDI_Recv failed". The engine now runs
      each open-shell calculation in a separate process, and does any calculation
      whose process dies with the MOPAC program instead. Closed-shell structures are
      calculated as before.

2026.11.11 -- Settings fingerprints for MOPAC's model-chemistry calculations
    * Calculations through a MOPAC **Model Chemistry** (e.g. ``MOPAC:PM7``), whether in
      the MDI engine or as separate MOPAC calculations on a queue, now carry a
      fingerprint of their settings -- MOPAC's version, the method, MOZYME and the SCF
      tolerance -- like the other codes' calculations. Both routes give the same
      fingerprint for the same calculation, so steps that reuse results, such as
      **Thermochemistry** with its fragment store, can tell which stored MOPAC results
      match the calculation they need.

2026.11.9 -- Bug fixes for the Lewis structure
    * Fixed a bug in the ion-table parse, which no longer crashes on Li₂ and Na₂, and no
      longer overwrites the system charge with an ion’s charge; 
    * A connectivity fallback, which uses neighbors with matching bond orders and
      leaves the bonds alone when MOPAC gives no structure.

2026.11.5 -- Tight convergence on request for finite differences
    * Steps that take finite differences of MOPAC's gradients over its MDI engine, such
      as the new Vibrational Analysis step, can now ask for tight convergence: every
      calculation then converges to a relative tolerance of 0.001 instead of 1.0. The
      engine starts each SCF from the previous structure's density, and at the default
      tolerance that left noise depending on the previous structure (water's
      anharmonic force constants: 447 cm^-1 of noise at 1.0, 22 at the 0.01 that
      PRECISE gives, 3.5 at 0.001).

2026.10.24 -- The optimized structure keeps its name
    * The structures that optimizations write are now named '{current name} optimized
      with {Hamiltonian}' by default, keeping the name the structure had, such as a
      title read from an SDF file: 'DMC_cc optimized with PM7'. Before, every
      structure was named 'optimized with <Hamiltonian>', so the titles of several
      molecules were lost. Flowcharts already saved keep their setting, and the
      previous choice remains in the list. Needs seamm 2026.10.24.

2026.10.18 -- Internal: read the output files of tasks from disk
    * seamm-exec 2026.10.18 records where each file a task returns is, not its contents,
      since they can be gigabytes. The MOPAC step reads the files it needs with
      ``result.read()``, from disk or the task archive, and requires that version of
      seamm-exec.

2026.10.8.1 -- Each job of a MOPAC run is its own timing record
    * ``TIMING_SPEC`` adds ``neighbours``, the mean number of atoms within 8 Å, as a
      size variable: MOZYME's cost per atom is about 8 times higher in a 1,000-atom
      water cluster than along a 900-atom alkane chain. Needs seamm-exec 2026.10.8.1
      to record it.
    * A run with several jobs -- a MOZYME calculation and its follow-up -- writes one
      timing record per job, each with its own regime, geometry cycles and time, so a
      follow-up that runs the traditional SCF is counted as that, not as MOZYME. Each
      job's time is the difference of MOPAC's cumulative clock, read in seconds,
      minutes or hours; MOPAC's "TOTAL JOB TIME", which adds the cumulative values,
      overstated two-job runs by about a factor of two. The time outside MOPAC's
      clock -- a traditional SCF on 900 atoms spends 13 s writing its output -- goes
      to the jobs in proportion to their own time.
    * ``TIMING_SPEC`` gives each regime a fixed cost per run (``setup_by``), fitted in
      geometry cycles: MOZYME's localization of the orbitals measured at about one
      cycle on ChemAI up to a few thousand atoms.
    * Bond orders are part of the cost model's method class: MOPAC calculates them
      after the SCF, outside its own clock, and for a traditional SCF on 900 atoms
      they take about as long as the SCF itself.
    * The timing benchmark runs without bond orders, plus a few runs with them at
      302 and 902 atoms to give their cost; adds the follow-up that runs a
      traditional SCF after MOZYME, for energies (to 902 atoms) and optimizations
      from 300 atoms; and, for the large sizes, water spheres packed by Packmol
      (999 atoms in the quick tier; 3,000 and 9,999 in the full, the largest with
      MOZYME and no follow-up) in place of the 3,002-atom alkane. A 3D cluster is what
      large MOPAC calculations usually are, and building a 10,000-atom chain from
      SMILES took over an hour.

2026.10.8 -- The cost model counts geometry cycles and scales each regime separately
    * ``TIMING_SPEC`` counts an optimization's work in geometry cycles rather than
      SCF runs, which MOPAC reports as 1 or 2 for an optimization of any length, so
      optimizations were predicted about ten times too short. It also names the
      regime (``slope_by``), so MOZYME and the traditional SCF each get their own
      size exponent. On ChemAI's benchmark every MOPAC run is now predicted within
      a factor of 2 (from 79%). Needs seamm-exec 2026.10.8 for the regimes; older
      versions ignore it.

2026.10.7 -- The step declares what its cost model is made of, and its benchmark
    * Bugfix: a MOPAC model-chemistry task's analysis failed under seamm-exec
      2026.10.7 (``analyze_task() got an unexpected keyword argument 'task'``):
      it now takes the task and, like the step's own runs, records the run's
      timing from it.
    * ``mopac_step.TIMING_BENCHMARK`` tells seamm_exec's seed benchmark what to run
      for MOPAC: eight molecules from water to a 3000-atom alkane with PM7 and
      PM6-ORG, as energies and optimizations, both regimes (MOZYME and the
      traditional SCF) from 300 atoms, with size limits per tier; on one core.
    * ``mopac.TIMING_SPEC`` -- basis functions and atoms as size variables, the
      Hamiltonian and regime as the method class, the task, SCFs as the unit, no
      parallel exponent -- is passed when a run is recorded (seamm-exec 2026.10.6.1
      writes it beside the records), so the cost model is fitted from the step's own
      description rather than a table in seamm-exec.
    * Removed the support for running MOPAC in a Docker container, and the Docker
      image recipe, which were no longer used or maintained.
    * Requires Python 3.12 and seamm-exec 2026.10.6.1.

2026.10.6 -- Timing records that a cost model can be fitted to
    * Each MOPAC run appends a record to ``~/.seamm.d/timing/mopac.csv`` through
      ``seamm_exec.record_task_timing`` -- the machine class, cores, wall time and
      outcome from the task layer, and the descriptors of the calculation: the
      Hamiltonian, the kind of task (energy, gradient, optimization, force
      constants), the regime actually used (``mozyme`` or ``scf``, read from the
      output, since MOPAC may not use MOZYME even when asked), the atoms, heavy
      atoms, basis functions, electrons, charge and multiplicity, the SCFs and
      geometry cycles, and MOPAC's own job time. This replaces the step's own CSV
      (SMILES, formula and keyword text, hostname), which grew without bound. See
      seamm_exec's campaign of 2026-10-05.
    * Requires seamm-exec 2026.10.6.
2026.10.5 -- Bugfix: rerun MOPAC when its input changed; the MDI engine's Python
    * A MOPAC calculation is reused from an earlier run in the same directory only if
      its input is unchanged; a leftover success marker no longer skips a changed
      calculation.
    * The MDI engine is started with its conda environment's own Python, found by
      path (or asked of conda), so a virtual environment earlier on the PATH cannot
      be picked up instead (#161).
2026.10.3.2 -- Declare the sign of the stress from MOPAC
    * MOPAC's model chemistries now state that the stress they return for a periodic
      system is a pressure (positive when the system pushes outward), so steps such as
      the MBE step can use MOPAC's stress for a periodic cell.
2026.10.3.1 -- MOPAC calculations for many structures on a cluster queue
    * With a MOPAC model chemistry, the Energy step, the Dimer Builder and Normal Mode
      Sampling send each molecule to the cluster as a separate MOPAC calculation when
      the job's target sends its calculations to a queue; a rerun reuses the ones
      that had finished. On this machine they keep using MOPAC's MDI engine.
    * The energy is the heat of formation, as from the MDI engine, and the gradients
      agree with the engine's. Periodic and open-shell structures always use the MDI
      engine.
    * How MOPAC is run is worked out on the machine that runs it, from that machine's
      ``mopac.ini``, including conda and environment-module installations.
    * Requires seamm-exec 2026.10.3 or later.

2026.10.3 -- Bugfix: forces from the MOPAC MDI engine were 3.57 times too large
    * Driven over MDI (the Energy step's gradients, LAMMPS QM/MD with a MOPAC
      model chemistry, and Normal Mode Sampling's finite-difference Hessian),
      MOPAC returned forces 3.57 times too large: the conversion from kcal/mol/Å
      to hartree/bohr multiplied by bohr/Å instead of Å/bohr. Energies were
      right. Results computed with MOPAC over MDI since 2026-06-23 that used the
      forces -- gradients, QM/MD trajectories, MOPAC normal-mode frequencies
      (about 1.89 times too high) -- should be recomputed.
    * A test now compares the engine's forces with a finite difference of its
      energies.

2026.10.2 -- MOPAC runs as a task; failures are reported with the reason
    * MOPAC now runs through SEAMM's task layer, still in the step's directory so its
      output can be watched as it runs. A failed run is now reported with the reason,
      for example its return code.
    * Rerunning a job in the same directory reuses a MOPAC calculation that had
      finished with the same input. A MOPAC step that had completed was already skipped
      on a rerun; now the Lewis structure calculation, and a calculation that finished
      just before the job was stopped, are reused too.
    * Otherwise nothing changes: the output files are where they always were and the
      results are the same. The record of the calculations is in
      ``tasks/manifest.json`` in the step's directory.
    * Requires seamm-exec 2026.10.2 or later.

2026.10.1 -- Settings that depend on each other; MOZYME force constants
    * The dialogs show only the settings that apply with the current choices, and SEAMM's
      flowchart tools use the same rules: UHF and MOZYME only for Hartree-Fock; the CI
      settings only for CI calculations; the COSMO settings only with COSMO; the
      gradient criterion, Hessian recalculation, trust radius, pressure and shear only
      where they apply.
    * The structure to start from is now shown in the dialog. Bugfix: choosing
      ``initial`` after the first sub-step raised an UnboundLocalError.
    * Bugfix: force constants with MOZYME raised NotImplementedError. MOPAC's FORCE works
      with MOZYME, so only the follow-up calculation is dropped there.
    * Bugfix: two errors in the descriptions printed in the output.
    * Documented in the user guide. Needs seamm 2026.10.1.
    * Internal: CI now installs the package's declared dependencies with uv rather than
      a conda test environment; seamm-exec, which it uses, is now declared.

2026.7.27 -- Bugfix: run MOPAC single-threaded when driven over MDI
    * When another step drove MOPAC through the MDI engine (QM/MD, and the Dimer
      Builder's energy-based contact), MOPAC was not held to a single thread the
      way a normal MOPAC step is, so it spread across all available cores. Since
      these drivers issue many small calls one after another, the extra threads
      only oversubscribed the cores and could slow the run. The MDI engine now
      pins MOPAC -- and the linear-algebra libraries it calls -- to a single
      thread, matching the normal MOPAC step. Set ``OMP_NUM_THREADS`` in the
      environment to override.

2026.7.6 -- Quieter MDI engine logging
    * The MDI engine used to drive MOPAC from other steps (QM/MD, and the Dimer
      Builder's energy-based contact) logged its connection, setup, and timing
      lines at INFO, which cluttered the driving step's output. These are now at
      DEBUG, so normal runs are quiet.

2026.3.1 -- Internal: switching from deprecated library pkg_resources to importlib

2025.12.21 -- Fixed an issue with periodic systems and lattice size
    * Mopac is sensitive to where the atoms are in periodic systems, and stops with a
      warning if the atoms are too far out of the unit cell. SEAMM now avoids this by
      translating the atoms into the unit cell before running MOPAC.
    * Added error checking for a bond matrix with incompatible size to the number of
      atoms and print a warning but continue.
    * For periodic systems, avoid calculating the RMS and maximum displacement of atoms,
      which is not well-defined and also causes problems in the current code.

2025.12.20 -- Added control over cell optimization for periodic systems
    * Added control over whether to shear the cell when optimizing, and also to couple
      the diagonal directions so they have identical values.
    * Enhanced the output to show changes in the cell parameters, volume, and denisty
      and also to print the stress.
    * Added an option to save the gradients to the configuration.

2025.10.22 -- Bugfix: corrected incorrect keywords
    * Some of the keywords in the metadata had '=xxx' as part of the keyword. This was
      incorrect and stripped leaving just the keyword.
      
2025.5.7.1 -- Bugfix: typo in PM6-ORG reference BibTeX

2025.5.7 -- Bugfix and added the reference for PM6-ORG
   * Added the reference for PM6-ORG
   * Fixed a bug that was resulting in deleting atoms from other configurations when
     updating the structure after minimization.
     
2025.3.6 -- Updated the installer and added timing information
   * Updated the MOPAC installer to work with recent changes in the SEAMM installer.
   * Saving timing information to ~/SEAMM/timing/mopac.csv for tools to predict the
     length of calculations.
   * Corrected a small issue with the RMSD calculations.

2025.2.24 -- Changed the structure option to "Discard the structure".

2025.2.23 -- Added RMSD and ability to discard the optimized stucture
   * Added the RMSD between the initial and final structures during optimization, make
     the RMSD, maximumim displacement, and the index of the maximally displaced atom
     results that can be tabulated and stored.
   * Added an option to discard the structure from an optimization.
     
2024.12.9 -- Add the force constants as a property.
   * Add the force constants as a property of the configuration when running
     thermodynamics, IR, or force constants calculations.
     
2024.10.15 -- Bugfix: error if used in a loop and previous directories deleted.
   * The code crashed if called with a loop in the flowchart, and the last directory of
     a previous loop iteration was deleted before running the next iteration.
     
2024.8.21 -- Bugfix for PM7-TS and optimization, GUI clean up for CI calculations.
  * Calculations using PM7-TS do not write information to the AUX file, so added code to
    get the energy from the output file.
  * For optimizations, the option for the frequency of calculating the force constants
    and the maximum radius of convergence were missing from the GUI for the EF
    method. The frequency also was not being correctly handled in the input to MOPAC.
  * The GUI for using CI calculations was cleaned up.
    
2024.8.17 -- Added CI calculations and better handling of transition states
  * Added ability to do the various types of CI calculations that MOPAC supports.
  * Improved the handling of TS calculations and added NLLSQ and SIGMA methods in
    the optimization step.
  * Added option to correctly handle transition states in the thermodynamics step and
    improved the output to include the imaginary and low-lying frequencies.
    
2024.7.29 -- Bugfix in bond analysis for atoms and mopac.ini
  * Fixed a bug in the bond analysis that caused the code to crash for calculations on
    atoms. 
  * Fixed a bug in the mopac.ini file created if it did not exists that caused the code
    to crash when the calculation was run.

2024.5.14 -- Added output of energy & gradients to JSON
   * To support the Energy Scan step.
     
2024.3.17 -- Updated installation
  * Updated the installation to reflect the new way to install SEAMM plug-ins to support
    both Conda and Docker
    
2024.1.16 -- Added support for containers.
  * Added access to the new PM6-ORG parameterization and made it the default, though PM7
    is still preferred for materials simulation. PM6-ORG handle organic and biomolecules
    well.
  * Made the Lewis structure analysis more robust and added information to the output.
  * Provided an option for the Lewis structure calculation to set the charge of the
    system to that calculaed by the Lewis structure.
  * Added support for containers
  * Made default to run serially, since parallel doesn't provide much benefit.
  * Fixed bug in analysis if optimization doesn't converge.

2023.12.18 -- Added readonly flag
  * Added a flag to prepare the input but not run the calculation.
    
2023.11.15 -- More updates for v2022.1.0
  * Added PM6-ORG Hamiltonian to options
  * Added other new data types for the AUX file.
    
2023.11.14 -- Updated for MOPAC v2022.1.0
  * MOPAC v2022.1.0 added GRADIENT_NORM_UPDATED to the AUX file. This updates adds it to
    the results recognized by the plug-in
    
2023.10.30 -- Updated to standard structure handling
  * Adds IUPAC names, InChI and InChIKey as possible names for configurations
  * Cleaned up output to be properly indented and laid out.
    
2023.8.30 -- Support for spacegroup symmetry

2023.7.27 -- Bugfix: printing bond order info
  * If the bond orders were printed but not used on the system, the code crashed.
    
2023.7.26 -- Added output of bond orders
  * Also added capability to use the bond orders to put bond multiplicities on the
    structure.
    
2023.7.24 -- Bugfix in Lewis structure with bond orders
  * Major issue in getting the bonds from the Lewis structure where the atoms and bond
    orders were mixed up.
    
2023.6.5 -- Bugfix working around MOPAC problem
  * MOPAC is not consistent about putting end of file and end of program markers in the
    AUX file. This caused carashed in SEAMM, which this fixes until MOPAC can be
    corrected.
    
2023.4.24 -- Bugfixes for Lewis structure
  * Correctly handle periodic systems in Lewis structure.
  * Fixed and issue with the Lewis structure GUI not displaying all the widgets.
    
2023.3.31 -- Bugfix
  Lewis structure could reference a variable before it was set, and crash.
  
2023.3.15 -- Bugfix
  A copy of the input and output files for MOPAC was inadvertently written to the main
  job directory. This has been fixed.
  
2023.2.13 -- Added Lewis Structure step
  Provide access to the 'LEWIS' keyword in MOPAC for generating the Lewis dot
  structure. This step also allows assigning the bonds of the system using either the
  connectivity or the Lewis structure.
  
2022.11.18 -- Printing spins on atoms
  Fixed an oversight that preventing printing spins on the atoms, and storing them on
  the structure. Also increased the precision of the AUX file so have coordinates to
  seven decimals, which should maintain symmetry better.
  
2022.11.4 -- Added ForceConstant substep
  Calculates and writes the Hessian (force constant) matrix to disk. Works for both
  molecular and periodic systems, and provides an option to control which parts of the
  Hessian matrix are written. Defaults to the full matrix. Also provides options to
  control the units of the output, with default of N/m for the atom block of the
  Hessian as well as the atom-cell off-diagonal block, and GPa for the cell block.

2021.2.11 (11 February 2021)
----------------------------

* Updated the README file to give a better description.
* Updated the short description in setup.py to work with the new installer.
* Added keywords for better searchability.

2021.2.4 (4 February 2021)
--------------------------

* Updated for compatibility with the new system classes in MolSystem
  2021.2.2 release.

2020.12.5 (5 December 2020)
---------------------------

* Internal: switching CI from TravisCI to GitHub Actions, and in the
  process moving documentation from ReadTheDocs to GitHub Pages where
  it is consolidated with the main SEAMM documentation.

2020.11.2 (2 November 2020)
---------------------------

* Updated to be compatible with the new command-line argument
  handling.

2020.10.7 (7 October 2020)
----------------------------

* Updated to handle citations using the new framework.

2020.9.29 (29 September 2020)
-----------------------------

* Updated to be compatible with the new system classes in MolSystem.

2020.8.1 (1 August 2020)
------------------------

* Fixed bug caused by coordinates being strings, not numbers, in some
  cases.

2020.7.0 (23 July 2020)
-----------------------

* Improved the text output when running.

0.9 (15 April 2020)
-------------------

* General bug fixes and cleanup of the code.

0.7.0 (17 December 2019)
------------------------

* Consolidating minor changes and making a uniform release at year's
  end.

0.5.1 (29 August 2019)
----------------------

* First version that runs correctly and generates output.

0.2.0 (13 August 2019)
----------------------

* First release on PyPI.
