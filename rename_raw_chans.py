import tempfile
import shutil
import tkinter as tk
from tkinter import filedialog
from pathlib import Path
import numpy as np
import mne
import pyedflib


import warnings

warnings.filterwarnings(
    'ignore',
    message=r'.*EDF\+ can only save 8 chars.*',
    category=UserWarning
)


def export_bdf(raw, fname_bdf):
    target_path = Path(fname_bdf)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    data = raw.get_data()
    sf = float(raw.info["sfreq"])
    chan = list(raw.ch_names)

    with tempfile.NamedTemporaryFile(suffix='.bdf', delete=False) as tmp:
        tmp_path = Path(tmp.name)

    f = None
    try:
        f = pyedflib.EdfWriter(str(tmp_path), len(chan), file_type=pyedflib.FILETYPE_BDFPLUS)

        signals_headers = []
        for idx, ch in enumerate(chan):
            sig = data[idx, :]
            phys_min = float(np.min(sig))
            phys_max = float(np.max(sig))

            if np.isclose(phys_min, phys_max):
                phys_min -= 1e-6
                phys_max += 1e-6

            signals_headers.append({
                'label': ch,
                'dimension': 'V',
                'sample_frequency': sf,
                'physical_min': phys_min,
                'physical_max': phys_max,
                'digital_min': -8388608,  # 24-bit signed: -2^23
                'digital_max': 8388607,   # 2^23 - 1
                'prefilter': '',
                'transducer': ''
            })

        with warnings.catch_warnings():
            warnings.filterwarnings(
                'ignore',
                message=r'.*EDF\+ can only save 8 chars.*',
                category=UserWarning
            )
            f.setSignalHeaders(signals_headers)
            f.writeSamples(data)

            for annot in raw.annotations:
                onset_sec = float(annot['onset'])
                duration_sec = float(annot.get('duration', 0))
                description = str(annot['description'])
                f.writeAnnotation(onset_sec, duration_sec, description)

        f.close()
        f = None

        shutil.move(str(tmp_path), str(target_path))

    finally:
        if f is not None:
            try:
                f.close()
            except Exception:
                pass
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass

    return chan, sf

ch_renamed = {
    '1': 'Fp1',
    '2': 'Fp2',
    '3': 'F7',
    '4': 'F3',
    '5': 'Fz',
    '6': 'F4',
    '7': 'F8',
    '8': 'Ft9',
    '9': 'Fc5',
    '10': 'Fc1',

    '11': 'Fc2',
    '12': 'Fc6',
    '13': 'Ft10',
    '14': 'T7',
    '15': 'C3',
    '16': 'C4',
    '17': 'T8',
    '18': 'Tp9',
    '19': 'Cp5',
    '20': 'Cp1',

    '21': 'Cp2',
    '22': 'Cp6',
    '23': 'Tp10',
    '24': 'P7',
    '25': 'P3',
    '26': 'Pz',
    '27': 'P4',
    '28': 'P8',
    '29': 'O1',
    '30': 'ECG',

    '31': 'O2',
    '32': 'Fpz',
    '33': 'Af7',
    '34': 'Af3',
    '35': 'Af4',
    '36': 'Af8',
    '37': 'F5',
    '38': 'F1',
    '39': 'F2',
    '40': 'F6',

    '41': 'Ft7',
    '42': 'Fc3',
    '43': 'Fcz',
    '44': 'Fc4',
    '45': 'Ft8',
    '46': 'C5',
    '47': 'C1',
    '48': 'C2',
    '49': 'C6',
    '50': 'Tp7',

    '51': 'Cp3',
    '52': 'Cpz',
    '53': 'Cp4',
    '54': 'Tp8',
    '55': 'P5',
    '56': 'P1',
    '57': 'P2',
    '58': 'P6',
    '59': 'Po7',
    '60': 'Po3',

    '61': 'Poz',
    '62': 'Po4',
    '63': 'Po8',

    'Aux1.1': 'COILRF',
    'Aux1.2': 'COILRB',
    'Aux2.1': 'COILLF',
    'Aux2.2': 'COILLB',

}

# Автоматическое определение рабочего стола текущего пользователя
desktop = Path.home() / 'Desktop'
default_dir = desktop if desktop.exists() else Path.home()

root = tk.Tk()
root.withdraw()
root.attributes('-topmost', True)

selected_file = filedialog.askopenfilename(
    title='Выберите BDF-файл записи ЭЭГ',
    initialdir=default_dir,
    filetypes=[
        ('BioSemi / NeoRec BDF', '*.bdf'),
    ]
)
root.destroy()

if not selected_file:
    raise FileNotFoundError('Выбор файла отменён пользователем.')

bdf_path = Path(selected_file)
base_dir = bdf_path.parent

print(f'Загружается файл: {bdf_path}')
raw = mne.io.read_raw_bdf(bdf_path, preload=True, verbose=True)

raw.rename_channels(ch_renamed)

print(raw.ch_names)

fname_bdf = bdf_path.with_name(f'{bdf_path.stem}_ch_names.bdf')

chan, sf = export_bdf(raw, str(fname_bdf))
print(f'Сохранено в: {fname_bdf}')