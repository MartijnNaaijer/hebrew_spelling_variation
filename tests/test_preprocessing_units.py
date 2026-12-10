"""
Unit tests of the preprocessing code on small, hand-made examples. They do not need the Text-Fabric corpora.
"""
import pandas as pd
import pytest

from parse_matres_mt import MatresParserBHSA, add_dashes
from selection import feature_mask
from steps import get_vowel_indices_first_and_last_syllables, get_syllable_pattern, add_syllable_rows, \
    remove_reconstructed_syllables, split_off_other_vowel_endings, remove_final_yod, add_neighboring_vowel_letter, \
    remove_syllables_without_variation, add_matres_patterns, correct_syllables
from verb_steps import make_ptc_patterns, correct_infc_lamed_he, remove_reconstructed_nme,move_construct_yod_of_dss_participles, \
    remove_root_letter_endings_of_active_participles, add_nme_type, align_rec_cor_signs_with_hiphil_stem
from words import parse_nme_dss, to_hebrew, get_prs, DSSWordProcessor
from parallels import lcs_alignment, match_words, compare_lexemes
from special_data import dss_feature


# words.py

@pytest.mark.parametrize('args, expected', [
    (('DBRJM', 'DBR/', 'a', 'pl', 'm', 'subs', ''), ('DBR', 'JM')),     # masculine plural
    (('DBRJ', 'DBR/', 'c', 'pl', 'm', 'subs', ''), ('DBR', 'J')),       # plural construct
    (('TWRH', 'TWRH/', 'a', 'sg', 'f', 'subs', ''), ('TWR', 'H')),      # feminine singular
    (('TMJMM', 'TMJM/', None, 'pl', 'm', 'adjv', ''), ('TMJM', 'M')),  # only one M is removed
])
def test_parse_nme_dss(args, expected):
    assert parse_nme_dss(*args) == expected


def test_to_hebrew_uses_final_forms():
    assert to_hebrew('MLK') == 'מלך'
    assert to_hebrew('KMW') == 'כמו'


def test_to_hebrew_without_text_or_with_unknown_final_character():
    assert to_hebrew('') == ''
    assert to_hebrew(None) == ''
    assert to_hebrew('ML1') == ''


def test_get_prs():
    assert get_prs('+') == ''
    assert get_prs('+HM') == 'HM'


def make_dss_hiphil(stem, vt, gn, nu, ps):
    """A DSSWordProcessor without corpus, for testing the methods that only use its attributes."""
    word = DSSWordProcessor.__new__(DSSWordProcessor)
    word.vs, word.vt, word.gender, word.number, word.person = 'hif', vt, gn, nu, ps
    word.lexeme, word.glyphs, word.book, word.stem = 'CLM[', 'H' + stem, 'Isaiah', stem
    return word


def test_strip_verbal_ending_removes_only_the_ending():
    word = make_dss_hiphil('CLMTM', 'perf', 'm', 'pl', 'p2')
    word.strip_verbal_ending()
    assert word.stem == 'CLM'


def test_strip_verbal_ending_keeps_stem_without_ending():
    word = make_dss_hiphil('CLM', 'perf', 'm', 'sg', 'p3')
    word.strip_verbal_ending()
    assert word.stem == 'CLM'


# parse_matres_mt.py

@pytest.mark.parametrize('word, expected', [
    ('R;>CIJT', 'CPMCPMC'),   # rēʾšît: aleph and yod are vowel letters
    ('DAWID', 'CPCPC'),       # dawid: consonantal waw
    ('QOWL', 'CPMC'),         # qôl: waw after holem is a vowel letter
])
def test_matres_parser(word, expected):
    assert MatresParserBHSA(word).type_string == expected


def test_add_dashes():
    assert add_dashes('KOL-HA', 'CPCCP') == 'CPC-CP'


# selection.py

def test_feature_mask():
    words = pd.DataFrame({'sp': ['subs', 'verb', 'verb', 'verb', 'adjv'],
                          'vs': ['NA', 'qal', 'hif', None, 'NA'],
                          'vt': ['NA', 'ptca', 'perf', 'ptcp', 'NA'],
                          'lex': ['DBR/', 'KTB[', 'CLK[', 'KTB[', 'VWB/']})
    assert list(feature_mask(words, 'subs_adjv', 'mt')) == [True, False, False, False, True]
    assert list(feature_mask(words, 'ptc_qal', 'dss')) == [False, True, False, False, False]
    # The SP has no verbal stem, so all participles are selected.
    assert list(feature_mask(words, 'ptc_qal', 'sp')) == [False, True, False, True, False]
    assert list(feature_mask(words, 'hiph_triliteral', 'mt')) == [False, False, True, False, False]
    with pytest.raises(ValueError):
        feature_mask(words, 'unknown', 'mt')


# steps.py

@pytest.mark.parametrize('pattern, c_count, expected', [
    ('CMC', 2, [1]),
    ('CMCC', 3, ([1], [])),
    ('CCMC', 3, ([], [2])),
    ('CMCMC', 3, ([1], [3])),
])
def test_get_vowel_indices(pattern, c_count, expected):
    assert get_vowel_indices_first_and_last_syllables(pattern, c_count) == expected


@pytest.mark.parametrize('pattern, vowel_letters, syllable_type, expected', [
    ('CMCC', 'W', 'first', 'CMC'),
    ('CMCC', '', 'last', 'CC'),
    ('MCC', '', 'single', 'CCC'),
])
def test_get_syllable_pattern(pattern, vowel_letters, syllable_type, expected):
    assert get_syllable_pattern(pattern, vowel_letters, syllable_type) == expected


def test_add_matres_patterns():
    data = pd.DataFrame({'tf_id': [1, 2, 3], 'g_cons': ['HDBR', 'DBR', 'DBR'], 'stem': ['DBR', 'DBR', 'DBR']})
    with pytest.warns(UserWarning):  # the pattern of word 3 is too long
        result = add_matres_patterns(data, {1: 'CCCC', 3: 'CCCC'})
    assert list(result.pattern_g_cons) == ['CCCC', '', 'CCCC']
    assert list(result.pattern) == ['CCC', '', 'CCC']


def test_add_syllable_rows():
    data = pd.DataFrame({'tf_id': [1, 2, 3], 'stem': ['KTWB', 'QWL', 'B'], 'pattern': ['CCMC', 'CMC', 'C'],
                         'rec_signs': ['nnnn', 'nnn', 'n']})
    result = add_syllable_rows(data)
    assert list(zip(result.tf_id, result.type, result.vowel_letter, result.has_vowel_letter)) == [
        (1, 'last', 'W', 1), (1, 'first', '', 0), (2, 'single', 'W', 1)]


def test_align_rec_cor_signs_with_hiphil_stem():
    # TMC[LWN]J (1Q8 Isa 46:5): the L after the vowel position is reconstructed.
    # [M]BDJL: only the preformative is reconstructed. KRT: nothing is removed from the start.
    data = pd.DataFrame({'g_cons': ['TMCLWNJ', 'MBDJL', 'KRT'], 'stem': ['MCL', 'BDJL', 'KRT'],
                         'rec_signs': ['nnnrrrn', 'rnnnn', 'rnn'], 'cor_signs': ['nnnnnnn', 'ncnnn', 'nnn']})
    result = align_rec_cor_signs_with_hiphil_stem(data)
    assert list(result.rec_signs_stem) == ['nnr', 'nnnn', 'rnn']
    assert list(result.cor_signs_stem) == ['nnn', 'cnnn', 'nnn']


def test_remove_reconstructed_syllables():
    data = pd.DataFrame({'stem': ['KTWB', 'KTWB'], 'rec_signs_stem': ['nnrn', 'nnrn'],
                         'vowel_letter': ['W', ''], 'type': ['last', 'first']})
    assert list(remove_reconstructed_syllables(data).type) == ['first']


def test_split_off_other_vowel_endings_removes_one_letter():
    data = pd.DataFrame({'stem': ['THWW'], 'pattern': ['CCCM']})
    result = split_off_other_vowel_endings(data)
    assert list(result.stem) == ['THW']
    assert list(result.other_vowel_ending) == ['W']
    assert list(result.pattern) == ['CCC']


def test_remove_final_yod():
    data = pd.DataFrame({'lex': ['<NJ/', 'XLJ/', 'GWJ/'], 'stem': ['<NJ', 'XLJ>', 'GWJ'],
                         'pattern': ['CCC', 'CCCC', 'CMC'], 'other_vowel_ending': ['', '', '']})
    result = remove_final_yod(data)
    assert list(result.stem) == ['<N', 'XL', 'GWJ']  # GWJ/ has a consonantal yod
    assert list(result.other_vowel_ending) == ['J', 'J>', '']
    assert list(result.pattern) == ['CC', 'CC', 'CMC']


def test_add_neighboring_vowel_letter_uses_most_frequent_non_empty_vowel_letter():
    # Most rows of the lexeme have no vowel letter in the last syllable; the most frequent vowel letter is W.
    data = pd.DataFrame({'lex': ['BLT/'] * 3, 'type': ['last'] * 3,
                         'stem': ['BWLWT', 'BWLT', 'BLT'], 'g_cons': ['BWLWT', 'BWLT', 'BLT'],
                         'pattern': ['CMCMC', 'CMCC', 'CCC'], 'pattern_g_cons': ['CMCMC', 'CMCC', 'CCC'],
                         'vowel_letter': ['W', '', '']})
    assert list(add_neighboring_vowel_letter(data).neigh_vowel_letter) == [1, 1, 0]


def test_add_neighboring_vowel_letter_suffix():
    data = pd.DataFrame({'lex': ['QWL/'], 'type': ['single'], 'stem': ['QWL'], 'g_cons': ['QWLWT'],
                         'pattern': ['CMC'], 'pattern_g_cons': ['CMCMC'], 'vowel_letter': ['W']})
    assert list(add_neighboring_vowel_letter(data).neigh_vowel_letter) == [1]


def test_remove_syllables_without_variation():
    data = pd.DataFrame({'tf_id': [1, 2, 3, 4, 5, 6],
                         'lex': ['QWL/', 'QWL/', 'QWL/', 'MLK/', 'MLK/', 'MLK/'],
                         'type': ['single'] * 6,
                         'stem': ['QWL', 'QL', 'QWL', 'MLK', 'MLK', 'MLK'],
                         'pattern': ['CMC', 'CC', 'CMC', 'CCC', 'CCC', 'CCC'],
                         'vowel_letter': ['W', '', 'W', '', '', '']})
    assert list(remove_syllables_without_variation(data, entropy_threshold=0.05).lex) == ['QWL/'] * 3


# verb_steps.py

def test_make_ptc_patterns():
    data = pd.DataFrame({'stem': ['JWCB', 'QWTL'], 'g_cons': ['JWCBT', 'QWTLJM']})
    result = make_ptc_patterns(data)
    assert list(result.pattern) == ['CMCC', 'CMCC']
    assert list(result.pattern_g_cons) == ['CMCCC', 'CMCCMC']


def test_make_ptc_patterns_lamed_he_passive():
    # The final J of a passive participle of a lamed-he verb is the root letter (as in the BHSA).
    data = pd.DataFrame({'stem': ['NVWJ', 'PDWJJ', 'QWTJ'], 'g_cons': ['NVWJH', 'PDWJJ', 'QWTJ'],
                         'lex': ['NVH[', 'NVH[', 'QTL['], 'vt': ['ptcp', 'ptcp', 'ptca']})
    assert list(make_ptc_patterns(data).pattern) == ['CCMC', 'CCMCM', 'CMCM']


def test_correct_infc_lamed_he():
    data = pd.DataFrame({'stem': ['BNWT', 'BNT', 'BN'], 'pattern': ['CCMC', 'CCC', 'CC'], 'nme': ['', '', '']})
    result = correct_infc_lamed_he(data)
    assert list(result.stem) == ['BN', 'BN']
    assert list(result.nme) == ['WT', 'T']


def test_remove_reconstructed_nme_ignores_suffix():
    # 4Q37 Deut 5:1 <FWTM and 4Q51 2 Sam 24:17 R>TW: only the suffix is reconstructed (kept);
    # 1Q13 Deut 5:1 <FTM: T reconstructed; 4Q134 Deut 5:1 <FWTM: W reconstructed; <FWT without suffix (removed).
    data = pd.DataFrame({'rec_signs': ['nnnnr', 'nnnr', 'nnrr', 'rrrnn', 'nnnr'],
                         'nme': ['WT', 'T', 'T', 'WT', 'WT'],
                         'prs': ['M', 'W', 'M', 'M', None]})
    assert list(remove_reconstructed_nme(data).index) == [0, 1]


def test_move_construct_yod_of_dss_participles():
    data = pd.DataFrame({'scroll': ['1Qisaa', '1Qisaa', 'MT', '1Q8'],
                         'lex': ['JCB[', 'PDH[', 'JCB[', 'BKH['],
                         'nu': ['pl', 'pl', 'pl', 'sg'],
                         'nme': ['', '', '', ''],
                         'other_vowel_ending': ['J', 'WJJ', 'J', 'J']})
    result = move_construct_yod_of_dss_participles(data)
    assert list(result.nme) == ['J', 'J', '', '']
    assert list(result.other_vowel_ending) == ['', 'WJ', 'J', 'J']


def test_remove_root_letter_endings_of_active_participles():
    # III-he fem. sg. (as the masculine R<H), Qoh 10:5 JY> (as the masculine JY>), and a real ending (JWLDH)
    data = pd.DataFrame({'lex': ['R<H[', 'JY>[', 'JLD['], 'gn': ['f', 'f', 'f'], 'nu': ['sg', 'sg', 'sg'],
                         'prs': ['', '', ''], 'nme': ['H', '>', 'H'], 'has_nme': [1, 1, 1],
                         'stem': ['R<', 'JY', 'JWLD'], 'pattern': ['CC', 'CC', 'CMCC'],
                         'other_vowel_ending': ['', '', ''],
                         'rec_signs': ['nnn', 'nnn', 'nnnnn'], 'cor_signs': ['nnn', 'nnn', 'nnnnn'],
                         'rec_signs_stem': ['nn', 'nn', 'nnnn'], 'cor_signs_stem': ['nn', 'nn', 'nnnn']})
    result = remove_root_letter_endings_of_active_participles(data)
    assert list(result.nme) == ['', '', 'H']
    assert list(result.has_nme) == [0, 0, 1]
    assert list(result.stem) == ['R<', 'JY>', 'JWLD']
    assert list(result.pattern) == ['CC', 'CCC', 'CMCC']
    assert list(result.other_vowel_ending) == ['H', '', '']
    assert list(result.rec_signs_stem) == ['nn', 'nnn', 'nnnn']


def test_add_nme_type():
    data = pd.DataFrame({'nu': ['pl', 'pl', 'pl', 'pl', 'sg', 'sg', 'sg'],
                         'gn': ['f', 'm', None, None, 'f', 'f', 'm'],
                         'nme': ['T', 'JM', 'WT', 'J', 'T', '', '']})
    assert list(add_nme_type(data).nme_type) == ['fem_pl', 'masc_pl', 'fem_pl', 'masc_pl', 'fem_sg', 'none', 'none']


# parallels.py

def test_lcs_alignment():
    pairs = lcs_alignment('ABCBDAB', 'BDCABA')
    assert len(pairs) == 4
    assert all('ABCBDAB'[i] == 'BDCABA'[j] for i, j in pairs)
    assert lcs_alignment('', 'ABC') == []


def test_match_words_pairs_words_with_most_aligned_letters():
    # 1QIsaa Isa 9:8 JWCBJ against MT JCBJ; sin and shin are both '#'
    dss = [(1, 'W', False), (2, 'JWCBJ', True), (3, 'H', False), (4, '>RY', True), (5, '#M', True)]
    mt = [(10, 'W', False), (11, 'JCBJ', True), (12, 'H', False), (13, '>RY', True), (14, 'FM', True)]
    assert match_words(dss, mt) == {1: (10, 1), 2: (11, 4), 3: (12, 1), 4: (13, 3), 5: (14, 2)}


@pytest.mark.parametrize('lex, g_cons, mt_lex, mt_g_cons, expected', [
    ('DBR/', 'DBR', 'DBR/', 'DBR', 'match'),
    ('XLM[', 'TXLJMNJ', 'XLM=[', 'TXLJMNJ', 'homograph_marker'),
    ('KHN/', 'KHN', 'KHN[', 'KHN', 'pos_marker'),
    ('JNQ[', 'MJNQT', 'MJNQT/', 'MJNQT', 'different_lexeme'),
    ('XRC/', 'XRC', 'XRF/', 'XRF', 'different_lexeme'),     # sin and shin are not distinguished
    ('RKB[', 'RWKB', 'RKB/', 'RKB', 'different_text'),
    ('', 'KHN', 'KHN/', 'KHN', 'no_lexeme'),
])
def test_compare_lexemes(lex, g_cons, mt_lex, mt_g_cons, expected):
    assert compare_lexemes(lex, g_cons, mt_lex, mt_g_cons) == expected


# special_data.py

def test_dss_feature_applies_corrections():
    class Feature:
        def __init__(self, values):
            self.values = values

        def v(self, node):
            return self.values.get(node)

    class Features:
        def __init__(self):
            self.lex_etcbc = Feature({1908704: 'XLM[', 1: 'DBR/'})
            self.gn_etcbc = Feature({2096889: 'f'})

    F = Features()
    assert dss_feature(F, 'lex_etcbc', 1908704) == 'XLM=['   # corrected
    assert dss_feature(F, 'lex_etcbc', 1) == 'DBR/'          # not corrected
    assert dss_feature(F, 'gn_etcbc', 2096889) == 'm'


def test_correct_syllables():
    data = pd.DataFrame({'tf_id': [1, 1, 2], 'type': ['last', 'first', 'last'],
                         'vowel_letter': ['', '', 'W'], 'has_vowel_letter': [0, 0, 1]})
    corrected = correct_syllables(data, {(1, 'last'): 'J'})
    assert list(corrected.vowel_letter) == ['J', '', 'W']
    assert list(corrected.has_vowel_letter) == [1, 0, 1]
    with pytest.raises(ValueError):
        correct_syllables(data, {(3, 'last'): 'J'})

def test_parse_nme_dss_masculine_root_he():
    # The H of masculine nouns like JWRH/ and XZH=/ is a root letter; feminine TWRH/ keeps nme H.
    assert parse_nme_dss('JWRH', 'JWRH/', 'a', 'sg', 'm', 'subs', '') == ('JWRH', '')
    assert parse_nme_dss('XZH', 'XZH=/', 'a', 'sg', 'm', 'subs', '') == ('XZH', '')
    assert parse_nme_dss('TWRH', 'TWRH/', 'a', 'sg', 'f', 'subs', '') == ('TWR', 'H')

class _Morpho:
    def __init__(self, tag):
        self.tag = tag

    def v(self, _):
        return self.tag


def make_dss_word(sp, vt, vs='hif', gn='', nu='', lexeme='', stem='', nme='', morpho=''):
    """A DSSWordProcessor without corpus; F only provides the feature morpho."""
    word = DSSWordProcessor.__new__(DSSWordProcessor)
    word.F = type('F', (), {'morpho': _Morpho(morpho)})()
    word.tf_id = 1
    word.sp, word.vt, word.vs, word.gender, word.number, word.lexeme = sp, vt, vs, gn, nu, lexeme
    word.stem, word.nme, word.prs, word.uvf_n, word.nme_from_break = stem, nme, '', '', ''
    return word


@pytest.mark.parametrize('glyphs, morpho, vt, prs, uvf_n, nme_from_break', [
    ("TCXTW'N", 'vhi2mpXn', 'impf', '', 'N', ''),          # paragogic nun: not a suffix
    ("HGJD'H", 'vhvmsXh', 'impv', '', 'H', ''),            # paragogic he: not a suffix
    ("KJBCW'H", 'vqvmpX3fs', 'impv', 'H', '', ''),         # 3fs suffix
    ("JCRTW'N'K", 'vpi3mpXnX2fs', 'impf', 'K', 'N', ''),   # paragogic nun + suffix
    (">HB'H", 'vqcXh', 'infc', '', 'H', 'H'),              # feminine ending of the infinitive
])
def test_split_verbal_suffixes(glyphs, morpho, vt, prs, uvf_n, nme_from_break):
    word = make_dss_word('verb', vt, morpho=morpho)
    assert word.split_verbal_suffixes(glyphs)
    assert (word.prs, word.uvf_n, word.nme_from_break) == (prs, uvf_n, nme_from_break)


@pytest.mark.parametrize('vt, vs, gn, nu, lexeme, stem, nme, new_stem, new_nme', [
    ('perf', 'nif', 'm', 'pl', 'JTR[', 'NWTRT', 'M', 'NWTRTM', ''),   # M of the ending TM is verbal
    ('ptca', 'hif', 'f', 'sg', 'XRB[', 'MXRBT', '', 'MXRB', 'T'),      # feminine T of a hiphil participle
    ('ptca', 'qal', 'f', 'sg', 'JCB[', 'JWCBT', '', 'JWCBT', ''),      # qal: handled later in the pipeline
    ('infc', 'hif', '', '', 'JDH[', 'HWDWT', '', 'HWD', 'WT'),         # WT of a lamed-he infinitive
])
def test_correct_verbal_nme(vt, vs, gn, nu, lexeme, stem, nme, new_stem, new_nme):
    word = make_dss_word('verb', vt, vs=vs, gn=gn, nu=nu, lexeme=lexeme, stem=stem, nme=nme)
    word.correct_verbal_nme()
    assert (word.stem, word.nme) == (new_stem, new_nme)
