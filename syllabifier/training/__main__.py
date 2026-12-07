'''Train profiles and models for one language into an explicit folder.

Sources: CELEX (en, de, nl), Lexique or Wiktionary (fr), PhonItalia (it),
ESPADA (es; local use only).
'''

import argparse
import json
from importlib.metadata import version
from pathlib import Path

from ..languages import LANGUAGES, LanguageProfile
from ..models import (ClassifierSyllabifier, CountSyllabifier,
    MaximalOnsetSyllabifier, RuleSyllabifier)
from .classifier import train_classifier
from .counts import count_onsets_codas
from .dataset import (SYLLABIC_COPY_RULE, load_examples, overlap_audit,
    split_examples, syllabic_copies)
from .lexique import load_examples as load_lexique
from .phonitalia import load_examples as load_phonitalia
from .espada import load_examples as load_espada
from .wiktionary import load_examples as load_wiktionary
from .evaluate import evaluate

SOURCE_ALIASES = {'en': {'r': 'ɹ'}, 'de': {}, 'fr': {'r': 'ʁ', 'ɑ': 'a'},
    'it': {'tʃ': 't͡ʃ', 'dʒ': 'd͡ʒ', 'ts': 't͡s', 'dz': 'd͡z', 'i̯': 'j',
        'u̯': 'w', 'z': 's'},
    'es': {'tʃ': 't͡ʃ', 'i̯': 'j', 'u̯': 'w', 'ŋ': 'n', 'ɱ': 'n', 'z': 's'},
    'nl': {'w': 'ʋ', 'ʉ': 'ʏ', 'ɒː': 'ɔː', 'uː': 'u'}}


def train(language, output, celex_data=None, lexique_data=None,
        source=None):
    '''Audit, split, train, and evaluate one source language.
    language                en, de, fr, it, es, or nl
    output                  explicit output folder for JSON artifacts
    celex_data              optional licensed CELEX root
    lexique_data            optional Lexique383.tsv path
    source                  fr only: lexique (default) or wiktionary
    '''
    print(f'loading {language} pronunciations', flush=True)
    examples, inventory, audit = _load(language, celex_data, lexique_data,
        source)
    parts = split_examples(examples)
    train_set, dev, test = parts
    if not all(parts):
        raise ValueError('all train/dev/test partitions must be non-empty')
    print(f'{language}: {len(train_set)} train, {len(dev)} dev, '
        f'{len(test)} test', flush=True)
    audit['split'] = dict(zip(('train', 'dev', 'test'), map(len, parts)))
    audit.update(overlap_audit(parts))
    base_data = _base_profile_data(language, inventory, audit)
    profile = LanguageProfile(base_data)
    counts = count_onsets_codas(train_set, profile)
    profile_data = _with_clusters(base_data, counts,
        count_onsets_codas(examples, profile))
    shipped_profile = LanguageProfile(profile_data)
    copies = syllabic_copies(train_set, profile) if language == 'de' else []
    metadata = {'source': audit['source'], 'source_sha256':
        audit['source_sha256'], 'split': audit['split'],
        'split_method': 'md5(grouping key) modulo 10; test 0, dev 1',
        'grouping': audit['grouping'],
        'normalization': audit['normalization'],
        'deduplication': audit.get('deduplication',
            'identical phones and labels within lemma'),
        'classifier': {'min_count': 3, 'c': 1.0, 'random_state': 0},
        'artifact_policy': 'aggregate data; source records not included'}
    if 'linking_r_policy' in audit:
        metadata['linking_r_policy'] = audit['linking_r_policy']
        metadata['alternate_pronunciations'] = ('included under primary '
            'lemma key')
    metadata['tools'] = {name: version(name) for name in
        ('celex', 'phone-mapper', 'scikit-learn')}
    common = {'language': language, 'profile_version': 1,
        'metadata': metadata}
    count_artifact = {**common, **counts}
    classifier_metadata = dict(metadata)
    if copies:
        classifier_metadata['synthetic_training_examples'] = {
            'syllabic_copies': len(copies), 'rule': SYLLABIC_COPY_RULE,
            'split': 'training only'}
    classifier = {**common, 'metadata': classifier_metadata,
        **train_classifier(train_set + copies, profile)}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    _write(output / f'{language}.json', profile_data)
    _write(output / f'{language}_counts.json', count_artifact)
    _write(output / f'{language}_classifier.json', classifier)
    models = _models(language, shipped_profile, count_artifact, classifier)
    scores = _scores(models, test)
    for method, score in scores.items():
        print(f'{language} {method}: {score}', flush=True)
    training_phones = {phones for phones, _, _ in train_set}
    novel_test = [example for example in test
        if example[0] not in training_phones]
    evaluation = {'language': language, 'audit': audit, 'test': scores,
        'test_unseen_phone_sequences':
            _scores(models, novel_test) if novel_test else {},
        'caveat': f'{audit["grouping"]}; agreement with '
            f'{audit["source"]} syllabification conventions, not all '
            'dialects; rules splits with training-split onsets '
            'only'}
    test_copies = syllabic_copies(test, profile) if copies else []
    if test_copies:
        evaluation['test_syllabic_copies'] = _scores(models, test_copies)
        evaluation['test_syllabic_copies_rule'] = SYLLABIC_COPY_RULE
    report_dir = output / 'reports'
    report_dir.mkdir(exist_ok=True)
    _write(report_dir / f'{language}_evaluation.json', evaluation)
    return evaluation


def main():
    '''Parse the reproducible command-line training configuration.'''
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--language', choices=LANGUAGES, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--celex-data', type=Path)
    parser.add_argument('--lexique-data', type=Path)
    parser.add_argument('--source', choices=('lexique', 'wiktionary'))
    args = parser.parse_args()
    train(args.language, args.output, args.celex_data, args.lexique_data,
        args.source)


def _write(path, value):
    '''Write reproducible aggregate JSON, without lexical source records.'''
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')


def _base_profile_data(language, inventory, audit):
    '''Build the inventory before deriving cluster tables.'''
    name = {'en': 'English', 'de': 'German', 'fr': 'French',
        'it': 'Italian', 'es': 'Spanish', 'nl': 'Dutch'}[language]
    aliases = dict(SOURCE_ALIASES[language])
    if 'ɡ' in inventory['consonants'] and 'g' not in inventory['consonants']:
        aliases['g'] = 'ɡ'
    if language == 'de' and 'ai' in inventory['nuclei']:
        aliases['aɪ'] = 'ai'
    elif 'ɑɪ' in inventory['nuclei'] and 'aɪ' not in inventory['nuclei']:
        aliases['aɪ'] = 'ɑɪ'
    added_nuclei = []
    if language == 'de':
        added_nuclei = sorted({'n̩', 'l̩', 'm̩'} - set(inventory['nuclei']))
    nuclei = sorted(set(inventory['nuclei']) | set(added_nuclei))
    metadata = {'profile_version': 1, 'source': audit['source'],
        'status': 'experimental corpus-derived baseline',
        'source_sha256': audit['source_sha256'],
        'source_normalization': audit['normalization'],
        'inventory': 'observed parsed source phone roles',
        'additional_nuclei_unobserved_in_source': added_nuclei,
        'clusters': 'onsets: training-split syllables, used to split; '
            'legal_onsets: further onsets from all accepted source '
            'syllables, accepted by legality only; codas: all accepted '
            'source syllables; observed, not independently vetted',
        'coda_policy': 'unlisted codas are advisory',
        'variety': f'{audit["source"]} pronunciation conventions',
        'variety_policy': 'descriptive coverage; no dialect match gate',
        'syllabicity': 'explicit syllabic consonant phones are nuclei'}
    if 'linking_r_policy' in audit:
        metadata['linking_r_policy'] = audit['linking_r_policy']
    if added_nuclei:
        metadata['additional_nuclei_policy'] = ('authored explicit syllabic '
            'support; not observed in this CELEX source; the classifier '
            'trains on synthetic copies: ' + SYLLABIC_COPY_RULE)
    return {'language': language, 'name': name, **inventory, 'nuclei': nuclei,
        'aliases': aliases, 'onsets': [], 'codas': [], 'metadata': metadata}


def _with_clusters(profile_data, train_counts, all_counts):
    '''Return a profile copy with split, legality, and coda tables.
    profile_data            profile dict without cluster tables
    train_counts            training-split counts: onsets for splitting
    all_counts              all-data counts: legal onsets and codas
    '''
    data = dict(profile_data)
    data['onsets'] = [key.split() for key in train_counts['onsets']]
    data['legal_onsets'] = [key.split() for key in all_counts['onsets']
        if key not in train_counts['onsets']]
    data['codas'] = [key.split() for key in all_counts['codas']]
    return data


def _models(language, profile, count_artifact, classifier):
    '''Build the runtime models around a profile outside package data.'''
    return {'rules': RuleSyllabifier(language, profile),
        'maximal_onset': MaximalOnsetSyllabifier(language, profile),
        'counts': CountSyllabifier(language, count_artifact, profile),
        'classifier': ClassifierSyllabifier(language, classifier, profile)}


def _scores(models, examples):
    '''Evaluate every model on one example set.'''
    return {name: evaluate(model.boundary_indices, examples)
        for name, model in models.items()}


def _load(language, celex_data, lexique_data, source=None):
    '''Load examples from the language's source lexicon.
    source                  fr only: lexique (default) or wiktionary
                            (base-word entries of the French Wiktionary)
    '''
    if language == 'fr' and source == 'wiktionary':
        return load_wiktionary(subset='lemmas')
    if language == 'fr':
        return load_lexique(lexique_data)
    if language == 'it':
        return load_phonitalia()
    if language == 'es':
        return load_espada()
    return load_examples(language, celex_data)


if __name__ == '__main__':
    main()
