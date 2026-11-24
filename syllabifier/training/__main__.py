'''Train English/German models from licensed CELEX into an explicit folder.'''

import argparse
import json
import math
from importlib.metadata import version
from pathlib import Path

from ..languages import LanguageProfile
from ..learned import boundary_features
from .classifier import train_classifier
from .counts import count_onsets_codas
from .dataset import load_examples, overlap_audit, split_examples
from .evaluate import evaluate


def _write(path, value):
    '''Write reproducible aggregate JSON, without lexical source records.'''
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')


def _profile(language, inventory, audit):
    '''Build the inventory before deriving training-only cluster tables.'''
    name = {'en': 'English', 'de': 'German'}[language]
    aliases = {}
    if 'ɡ' in inventory['consonants'] and 'g' not in inventory['consonants']:
        aliases['g'] = 'ɡ'
    if language == 'en':
        aliases['r'] = 'ɹ'
    if language == 'de' and 'ai' in inventory['nuclei']:
        aliases['aɪ'] = 'ai'
    elif 'ɑɪ' in inventory['nuclei'] and 'aɪ' not in inventory['nuclei']:
        aliases['aɪ'] = 'ɑɪ'
    added_nuclei = []
    if language == 'de':
        added_nuclei = sorted({'n̩', 'l̩', 'm̩'} - set(inventory['nuclei']))
    nuclei = sorted(set(inventory['nuclei']) | set(added_nuclei))
    return {'language': language, 'name': name, **inventory, 'nuclei': nuclei,
        'aliases': aliases, 'onsets': [], 'codas': [],
        'metadata': {'profile_version': 1, 'source': 'CELEX-2',
            'status': 'experimental corpus-derived baseline',
            'source_sha256': audit['source_sha256'],
            'source_normalization': audit['normalization'],
            'linking_r_policy': audit['linking_r_policy'],
            'inventory': 'observed parsed source phone roles',
            'additional_nuclei_unobserved_in_source': added_nuclei,
            'clusters': 'training syllables only; not independently vetted',
            'coda_policy': 'unlisted codas are advisory',
            'variety': 'CELEX source pronunciation conventions',
            'variety_policy': 'descriptive coverage; no dialect match gate',
            'syllabicity': 'explicit syllabic consonant phones are nuclei'}}


def _learned_score(labels, boundary, profile, artifact, method, totals):
    '''Use inference-compatible features and count smoothing.'''
    if method == 'classifier':
        features = boundary_features(labels, boundary, profile)
        return artifact['intercept'] + sum(
            artifact['weights'].get(feature, 0.0) for feature in features)
    start = boundary - 1
    while start >= 0 and not profile.is_nucleus(labels[start]):
        start -= 1
    end = boundary
    while end < len(labels) and not profile.is_nucleus(labels[end]):
        end += 1
    clusters = (('codas', labels[start + 1:boundary]),
        ('onsets', labels[boundary:end]))
    score = 0.0
    for name, phones in clusters:
        table = artifact[name]
        cluster = ' '.join(phones)
        score += math.log((table.get(cluster, 0) + 0.5) /
            (totals[name] + 0.5 * (len(table) + 1)))
    return score


def predictor(profile, method, artifact=None):
    '''Build a predictor for a fresh profile outside installed package data.
    profile                 LanguageProfile for this training run
    method                  maximal_onset, counts, or classifier
    artifact                trained counts or classifier, when applicable
    '''
    totals = {}
    if method == 'counts':
        totals = {name: sum(artifact[name].values())
            for name in ('onsets', 'codas')}

    def predict(phones):
        profile.check_known(phones)
        labels = profile.canonical_labels(phones)
        nuclei = profile.nucleus_indices(labels)
        if not nuclei:
            raise ValueError('phone sequence has no nucleus')
        boundaries = []
        for left, right in zip(nuclei, nuclei[1:]):
            candidates = range(left + 1, right + 1)
            if method == 'maximal_onset':
                boundary = next((b for b in candidates
                    if profile.is_legal_onset(labels[b:right])), right)
            else:
                boundary = max(candidates, key=lambda b: _learned_score(
                    labels, b, profile, artifact, method, totals))
            boundaries.append(boundary)
        return boundaries
    return predict


def train(language, output, celex_data=None):
    '''Audit, split, train, and evaluate one source language.
    language                en or de
    output                  explicit output folder for JSON artifacts
    celex_data              optional licensed CELEX root
    '''
    print(f'loading {language} CELEX pronunciations', flush=True)
    examples, inventory, audit = load_examples(language, celex_data)
    parts = split_examples(examples)
    train_set, dev, test = parts
    if not all(parts):
        raise ValueError('all train/dev/test partitions must be non-empty')
    print(f'{language}: {len(train_set)} train, {len(dev)} dev, '
        f'{len(test)} test', flush=True)
    audit['split'] = dict(zip(('train', 'dev', 'test'), map(len, parts)))
    audit.update(overlap_audit(parts))
    profile_data = _profile(language, inventory, audit)
    profile = LanguageProfile(profile_data)
    counts = count_onsets_codas(train_set, profile)
    profile_data['onsets'] = [key.split() for key in counts['onsets']]
    profile_data['codas'] = [key.split() for key in counts['codas']]
    profile = LanguageProfile(profile_data)
    metadata = {'source': 'CELEX-2', 'source_sha256':
        audit['source_sha256'], 'split': audit['split'],
        'split_method': 'md5(primary lemma key) modulo 10; test 0, dev 1',
        'alternate_pronunciations': 'included under primary lemma key',
        'normalization': audit['normalization'],
        'linking_r_policy': audit['linking_r_policy'],
        'deduplication': 'identical phones and labels within lemma',
        'classifier': {'min_count': 3, 'c': 1.0, 'random_state': 0},
        'artifact_policy': 'aggregate data; licensed source not included'}
    metadata['tools'] = {name: version(name) for name in
        ('celex', 'phone-mapper', 'scikit-learn')}
    common = {'language': language, 'profile_version': 1,
        'metadata': metadata}
    count_artifact = {**common, **counts}
    classifier = {**common, **train_classifier(train_set, profile)}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    _write(output / f'{language}.json', profile_data)
    _write(output / f'{language}_counts.json', count_artifact)
    _write(output / f'{language}_classifier.json', classifier)
    scores, novel_scores = {}, {}
    training_phones = {phones for phones, _, _ in train_set}
    novel_test = [example for example in test
        if example[0] not in training_phones]
    for method, artifact in (('maximal_onset', None),
            ('counts', count_artifact), ('classifier', classifier)):
        scores[method] = evaluate(predictor(profile, method, artifact), test)
        if novel_test:
            novel_scores[method] = evaluate(
                predictor(profile, method, artifact), novel_test)
        print(f'{language} {method}: {scores[method]}', flush=True)
    evaluation = {'language': language, 'audit': audit, 'test': scores,
        'test_unseen_phone_sequences': novel_scores,
        'caveat': 'lemma-disjoint; homophones may cross partitions; '
            'agreement with CELEX partition conventions, not all dialects'}
    report_dir = output / 'reports'
    report_dir.mkdir(exist_ok=True)
    _write(report_dir / f'{language}_evaluation.json', evaluation)
    return evaluation


def main():
    '''Parse the reproducible command-line training configuration.'''
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--language', choices=('en', 'de'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--celex-data', type=Path)
    args = parser.parse_args()
    train(args.language, args.output, args.celex_data)


if __name__ == '__main__':
    main()
