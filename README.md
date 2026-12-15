# EEG_fMRI_2026
EEG-fMRI coregistration



## Channel Renaming & BDF+ Export (`rename_raw_chans.py`)

Prepares raw simultaneous EEG-fMRI recordings (`.bdf`) by mapping hardware channel IDs to standard 10–10 system labels and exporting the updated dataset to `*_ch_names.bdf`.

* Interactive Selection: Opens a native file dialog (defaulting to the Desktop) to pick the source `.bdf` file.
* Channel Mapping (67 channels): Maps 63 EEG channels to 10–10 scalp labels, channel `30` to `ECG`, and 4 auxiliary sensors (`Aux1.1`–`Aux2.2`) to `COILRF`, `COILRB`, `COILLF`, and `COILLB`.
* BDF+ Export (`export_bdf`): Saves 24-bit `BDF+` files via `pyedflib` with original sampling rate and event annotations (`raw.annotations`).