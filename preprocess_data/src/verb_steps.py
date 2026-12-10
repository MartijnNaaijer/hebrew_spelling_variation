"""
Processing steps for specific verbal forms and the particles. Like in steps.py, every step takes a DataFrame and
returns a new DataFrame.
"""
import numpy as np
import pandas as pd


def _move_final_letters_to_nme(data, mask, n_letters):
    """Moves the last n_letters of the stem (and pattern) to the start of nme, for the rows in mask."""
    data = data.copy()
    letters = data.stem.str[-n_letters:]
    data['stem'] = np.where(mask, data.stem.str[:-n_letters], data.stem)
    data['pattern'] = np.where(mask, data.pattern.str[:-n_letters], data.pattern)
    data['nme'] = np.where(mask, letters + data.nme, data.nme)
    return data


def _add_vowel_letter_columns(data, syllable_type, vowel_letter, has_vowel_letter):
    data = data.copy()
    data['type'] = syllable_type
    data['vowel_letter'] = vowel_letter
    data['has_vowel_letter'] = has_vowel_letter
    return data


def remove_hollow_roots(data):
    return data[~data.lex.str[1].isin(['W', 'J'])]


# Participles

def make_ptc_patterns(data):
    """Pattern for DSS and SP participles: every W and J is a vowel letter, except the first letter."""
    def ptc_pattern(text):
        return 'C' + ''.join(['C' if char not in {'J', 'W'} else 'M' for char in text])[1:]

    def consonantal_final_yod(pattern, stem, lex, vt):
        """In a passive participle of a lamed-he verb the J after the W is the root letter, as in the BHSA: NVWJ,
        and PDWJJ (plural construct, the last J is the ending)."""
        stem = str(stem)
        if vt != 'ptcp' or str(lex).strip('[').strip('=')[-1:] != 'H' or not stem.endswith('J') or len(pattern) < 3:
            return pattern
        root = len(stem) - 2 if stem.endswith('JJ') else len(stem) - 1
        return pattern[:root] + 'C' + pattern[root + 1:]

    data = data.copy()
    lexemes = data['lex'] if 'lex' in data else [''] * len(data)
    verbal_tenses = data['vt'] if 'vt' in data else [''] * len(data)
    data['pattern'] = [consonantal_final_yod(ptc_pattern(stem), stem, lex, vt)
                       for stem, lex, vt in zip(data.stem, lexemes, verbal_tenses)]
    data['pattern_g_cons'] = [ptc_pattern(g_cons) for g_cons in data.g_cons]
    return data


def select_sp_qal_participles(data):
    """The SP has no verbal stem yet. Qal participles are the participles that start with the stem."""
    return data[[stem == g_cons[:len(stem)] for stem, g_cons in zip(data.stem, data.g_cons)]]


def remove_useless_participles(data):
    """Removes participles without pattern (only MT cases have to have a pattern), with a pattern of one letter,
    of hollow roots, and of ayin-ayin roots where the last consonant has dropped."""
    data = data[[pat.count('C') > 0 for pat in data.pattern]]
    data = data[data.pattern.str.len() > 1]
    data = remove_hollow_roots(data)

    is_ayin_ayin = data.lex.str[1] == data.lex.str[2]
    ayin_ayin = data[is_ayin_ayin]
    keep = [(ay_ay_string in g_cons) or (vt == 'ptcp')
            for ay_ay_string, g_cons, vt in zip(ayin_ayin.lex.str[1:3], ayin_ayin.g_cons, ayin_ayin.vt)]
    return pd.concat([ayin_ayin[keep], data[~is_ayin_ayin]]).sort_values(by='tf_id')


def correct_active_participles(data):
    data = data.copy()
    # The model sometimes thinks that W has consonantal value, which is corrected here.
    consonantal_w = (data.pattern == 'CCCC') & (data.g_cons.str[1] == 'W')
    data['pattern'] = np.where(consonantal_w, 'CM' + data.pattern.str[2:], data.pattern)
    data['pattern_g_cons'] = np.where(consonantal_w, 'CM' + data.pattern_g_cons.str[2:], data.pattern_g_cons)

    # Remove feminine T.
    has_extra_t = (data.stem.str[-1] == 'T') & (data.lex.str[:3].str[-1] != 'T') & \
                  (data.gn == 'f') & (data.nu == 'sg')
    data = _move_final_letters_to_nme(data, has_extra_t, 1)
    data['has_nme'] = np.where(has_extra_t, 1, data.has_nme)

    data['pattern'] = 'C' + data.pattern.str[1:]
    return data[data.pattern.str.count('C') > 1]  # We keep cases like PNH[


def move_construct_yod_of_dss_participles(data):
    """In the DSS the yod of the plural construct (e.g. JWCBJ, 1QIsaa Isa 9:8) is not parsed as nme, and
    split_off_other_vowel_endings moves it to other_vowel_ending. For DSS plurals without nme, a final yod in
    other_vowel_ending is moved to nme, as in the MT."""
    data = data.copy()
    is_dss = ~data.scroll.isin(['MT', 'SP'])
    nme = data.nme.fillna('').astype(str)
    ending = data.other_vowel_ending.fillna('').astype(str)
    is_construct = is_dss & (data.nu == 'pl') & (nme == '') & ending.str.endswith('J') & (data.lex.str[2] != 'J')
    data['nme'] = np.where(is_construct, 'J', nme)
    data['other_vowel_ending'] = np.where(is_construct, ending.str[:-1], ending)
    return data


def remove_root_letter_endings_of_active_participles(data):
    """A feminine singular whose 'ending' is only the last root letter has no ending: nothing is added to the
    masculine form, only the vowel differs (author's decision, 2026-10-16). Examples: III-he R<H (MT nme H, as the
    masculine R<H) and III-aleph JY> in Qoh 10:5 (BHSA nme H, g_nme /@>; as the masculine JY>). Gender and number
    are kept. The H goes to other_vowel_ending as in the masculine; the aleph back to the stem, as a consonant."""
    data = data.copy()
    nme = data.nme.fillna('').astype(str)
    last_radical = data.lex.str[2]
    is_root_letter = (data.gn == 'f') & (data.nu == 'sg') & (data.prs.fillna('') == '') & \
                     nme.isin(['H', '>']) & (nme == last_radical)
    is_he = is_root_letter & (nme == 'H')
    is_aleph = is_root_letter & (nme == '>')
    data['other_vowel_ending'] = np.where(is_he, 'H' + data.other_vowel_ending.fillna('').astype(str),
                                          data.other_vowel_ending)
    data['stem'] = np.where(is_aleph, data.stem + '>', data.stem)
    data['pattern'] = np.where(is_aleph, data.pattern + 'C', data.pattern)
    for column in ['rec_signs', 'cor_signs']:
        data[f'{column}_stem'] = [signs[:len(stem)] if aleph else signs_stem for signs, signs_stem, stem, aleph
                                  in zip(data[column], data[f'{column}_stem'], data.stem, is_aleph)]
    data['nme'] = np.where(is_root_letter, '', nme)
    data['has_nme'] = np.where(is_root_letter, 0, data.has_nme)
    return data


def add_nme_type(data):
    """Adds the column nme_type, the grammatical nominal ending of a participle: none, fem_sg, masc_pl or fem_pl.
    The column nme is the ending as written, so it cannot tell a feminine plural without waw (MT nme T, BHSA WT)
    from a feminine singular. Plurals are typed by gender; a plural without gender by its nme. A feminine singular
    without written ending (see remove_root_letter_endings_of_active_participles) has nme_type none."""
    nme = data.nme.fillna('').astype(str)
    is_fem_plural_nme = nme.str.contains('WT') | nme.str.startswith('T')
    is_pl = data.nu == 'pl'
    data = data.copy()
    data['nme_type'] = np.select(
        [is_pl & (data.gn == 'f'),
         is_pl & (data.gn == 'm'),
         is_pl & is_fem_plural_nme,
         is_pl,
         (data.nu == 'sg') & (data.gn == 'f') & (nme != '')],
        ['fem_pl', 'masc_pl', 'fem_pl', 'masc_pl', 'fem_sg'],
        default='none')
    return data


def move_nme_t_of_passive_participles(data):
    has_nme_t = (data.stem.str[-1] == 'T') & (data.lex.str.strip('[').str.strip('=').str[-1] != 'T')
    data = _move_final_letters_to_nme(data, has_nme_t, 1)
    data['has_nme'] = np.where(has_nme_t, 1, data.has_nme)
    return data


def add_vowel_letter_active_participles(data):
    has_vowel_letter = data.pattern.str[1] == 'M'
    return _add_vowel_letter_columns(data, 'first', np.where(has_vowel_letter, data.stem.str[1], ''),
                                     np.where(has_vowel_letter, 1, 0))


def add_vowel_letter_passive_participles(data):
    has_vowel_letter = data.g_cons.str[2] == 'W'
    return _add_vowel_letter_columns(data, 'last', np.where(has_vowel_letter, 'W', ''),
                                     np.where(has_vowel_letter, 1, 0))


# Infinitive construct

def correct_infc_lamed_he(data):
    """Infc of lamed-he verbs end on WT or T. This is moved from the stem to nme."""
    data = _move_final_letters_to_nme(data, data.stem.str[-2:] == 'WT', 2)
    data = _move_final_letters_to_nme(data, (data.stem.str[-1] == 'T') & (data.stem.str.len() > 2), 1)
    data = data[data.stem.str.len() > 1]
    return data[data.nme.str.contains('T')]


def add_vowel_letter_infc_lamed_he(data):
    has_w = data.nme.str.contains('W')
    return _add_vowel_letter_columns(data, 'nme', np.where(has_w, 'W', ''), np.where(has_w, 1, 0))


def remove_reconstructed_nme(data):
    """Removes cases where the nme or the letter before it is reconstructed.
    rec_signs covers the whole word, so the signs of a pronominal suffix (prs) are left out first:
    a reconstructed suffix letter does not remove a form whose ending is preserved."""
    is_reconstructed = []
    for rec_signs, nme, prs in zip(data.rec_signs, data.nme, data.prs):
        nme = nme if isinstance(nme, str) else ''
        prs = prs if isinstance(prs, str) else ''
        signs = rec_signs[:len(rec_signs) - len(prs)]
        is_reconstructed.append('r' in signs[-(len(nme) + 1):])
    return data[~np.array(is_reconstructed, dtype=bool)]


def correct_infc_triliteral(data):
    """Moves a final T to nme and removes the forms that are not useful for the analysis."""
    has_extra_t = (data.stem.str[-1] == 'T') & (data.stem.str.len() > 1) & (data.lex.str[2] != 'T')
    data = _move_final_letters_to_nme(data, has_extra_t, 1)
    data = data[~data.lex.isin(['NTN[', 'LQX[', 'JD<['])]
    data = remove_hollow_roots(data)
    # Remove ayin-ayin verbs (SBB) with pattern SB. The second and third radical need to be there.
    data = data[[word.count(lex[1]) == 2 if (lex[1] == lex[2]) else True
                 for word, lex in zip(data.g_cons, data.lex)]]
    # Pe-yod verbs have a qal infc ending in T.
    data = data[data.lex.str[0] != 'J']
    data = data[~((data.lex.str[0].isin(['H', 'N'])) & (data.nme.str.contains('T')))]
    # Verbs with dropped first consonant
    data = data[(data.lex.str[0]) == (data.g_cons.str[0])]
    data = data[~data.nme.str[0].isin(['T', 'H'])]
    # With a prs, the sound shifts from o to a.
    data = data[data.prs.str.len() == 0]
    # Cases with a consonant dropped, etc. Only a few cases.
    return data[~data.pattern.isin(['CC', 'CCCM', 'CCM'])]


def add_vowel_letter_last_syllable_w(data):
    has_w = data.stem.str[-2] == 'W'
    return _add_vowel_letter_columns(data, 'last', np.where(has_w, 'W', ''), np.where(has_w, 1, 0))


# Infinitive absolute

def remove_useless_inf_abs(data):
    data = remove_hollow_roots(data)
    # Remove ayin ayin verbs where last consonant has dropped.
    data = data[~((data.lex.str[1] == data.lex.str[2]) & (data.stem.str.len() == 2))]
    # Remove lamed-he verbs
    return data[data.lex.str[2] != 'H']


# Niphal, hiphil and hophal of pe-yod verbs

def remove_useless_hif_nif_pe_yod(data):
    # In Niphal, waw is a mater only in perfect and participle. Other tenses are removed for the Niphal.
    data = data[((data.vs == 'nif') & (data.vt.isin(['perf', 'ptca', 'ptcp']))) | (data.vs.isin(['hif', 'hof']))]
    # Removes cases like: 230380 MT Isaiah 52 5 JLL[ JHJLJLW
    data = data[data.g_cons.str[1] != 'H']
    # Remove consonantal waw and yod in the MT
    return data[~((data.g_cons.str[1].isin(['J', 'W'])) & (data.pattern.str[0] == 'C') & (data.scroll == 'MT'))]


def add_vowel_letter_hif_nif_pe_yod(data):
    vowel_letter = np.where(data.g_cons.str[1].isin(['W', 'J']), data.g_cons.str[1], '')
    return _add_vowel_letter_columns(data, 'first', vowel_letter, np.where(np.isin(vowel_letter, ['W', 'J']), 1, 0))


# Triliteral hiphil

def select_relevant_hiphil_forms(data):
    return data[((data.vt == 'perf') & (data.ps == 'p3')) |
                ((data.vt == 'impf') & ~((data.ps.isin(['p2', 'p3'])) & (data.nu == 'pl') & (data.gn == 'f'))) |
                (data.vt == 'impv') |
                (data.vt.isin(['infc', 'ptca'])) |
                (data.vt == 'wayq')]


def align_rec_cor_signs_with_hiphil_stem(data):
    """The stem of a hiphil lacks the preformative or the H of the hiphil (JBDL has stem BDL), but rec_signs and
    cor_signs have a sign for every letter of the word. This takes the signs of the stem from the place where the stem
    starts in the word, instead of from the start of the word (add_rec_cor_stem_columns).
    Only for the triliteral hiphil: the stem of the pe-yod verbs starts with the vowel letter, and the analysed letters
    are there the first letters of the word."""
    data = data.copy()
    starts = [g_cons.find(stem) for g_cons, stem in zip(data.g_cons, data.stem)]
    for column in ['rec_signs', 'cor_signs']:
        data[f'{column}_stem'] = [signs[max(start, 0):max(start, 0) + len(stem)]
                                  for signs, stem, start in zip(data[column], data.stem, starts)]
    return data


def add_vowel_letter_hiphil(data):
    has_j = data.stem.str[-2] == 'J'
    return _add_vowel_letter_columns(data, 'last', np.where(has_j, 'J', ''), np.where(has_j, 1, 0))


# Particles

def remove_mt_particles_without_pattern(data):
    return data[((data.scroll == 'MT') & (data.pattern.str.count('C') > 0)) | (data.scroll != 'MT')]


def add_vowel_letter_particles(data):
    vowel_letter = data.g_cons.str[1:]
    return _add_vowel_letter_columns(data, 'single', vowel_letter, np.where(vowel_letter.str.len() > 1, 1, 0))
