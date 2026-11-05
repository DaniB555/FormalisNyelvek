from project.problem import Problem
import argparse
import re


class DFAMinimizer(Problem):

    def initialize_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument(
            '--mini',
            help='Minimize the given DFA.',
            action='store_true'
        )

    def is_chosen_problem(self, args):
        return bool(args.mini)

    def _state_sort_key(self, state_name):
        match = re.search(r'(\d+)$', state_name)
        if match:
            return (0, int(match.group(1)), state_name)
        return (1, state_name)

    def _rename_for_state(self, state_name, original_index):
        match = re.search(r'(\d+)$', state_name)
        if match:
            return f"s{match.group(1)}"
        return f"s{original_index}"

    def _minimize_partition(self, states, alphabet, transitions, accept_states):
        state_set = set(states)
        if not state_set:
            return []

        partition = []
        accepting = set(accept_states)
        non_accepting = state_set - accepting

        if accepting:
            partition.append(set(accepting))
        if non_accepting:
            partition.append(non_accepting)

        while True:
            index_by_state = {
                state: i
                for i, block in enumerate(partition)
                for state in block
            }

            new_partition = []
            for block in partition:
                groups = {}
                for state in sorted(block, key=self._state_sort_key):
                    signature = []
                    for symbol in alphabet:
                        targets = transitions.get(state, {}).get(symbol, set())
                        if not targets:
                            signature.append(-1)
                        else:
                            signature.append(
                                tuple(sorted(index_by_state.get(target, -1) for target in targets))
                            )
                    groups.setdefault(tuple(signature), set()).add(state)

                new_partition.extend(groups.values())

            if len(new_partition) == len(partition):
                normalized_old = tuple(
                    tuple(sorted(block, key=self._state_sort_key))
                    for block in partition
                )
                normalized_new = tuple(
                    tuple(sorted(block, key=self._state_sort_key))
                    for block in new_partition
                )
                if normalized_old == normalized_new:
                    partition = new_partition
                    break

            partition = new_partition

        block_to_representative = {}
        for block in partition:
            representative = min(block, key=self._state_sort_key)
            block_to_representative[tuple(sorted(block, key=self._state_sort_key))] = representative

        return partition, block_to_representative

    def run(self, args):
        input_file = args.input
        output_file = args.output

        with open(input_file, 'r', encoding='utf-8') as f:
            lines = [line.rstrip('\n') for line in f]

        if len(lines) < 4:
            raise ValueError('Invalid input: automaton definition is incomplete.')

        states = lines[0].strip().split()
        alphabet = lines[1].strip().split()
        start_state = lines[2].strip()
        accept_states = lines[3].strip().split()

        if not states:
            raise ValueError('No states defined.')
        if start_state not in states:
            raise ValueError(f'Invalid start state: {start_state}')

        for state in accept_states:
            if state not in states:
                raise ValueError(f'Invalid accept state: {state}')

        transitions = {state: {} for state in states}
        for line in lines[4:]:
            line = line.strip()
            if not line:
                continue

            tokens = line.split()
            if len(tokens) != 3:
                raise ValueError(f'Invalid transition line: {line}')

            source, symbol, target = tokens

            if source not in states:
                raise ValueError(f'Invalid state in transition: {source}')
            if target not in states:
                raise ValueError(f'Invalid state in transition: {target}')
            if symbol not in alphabet:
                raise ValueError(f'Invalid symbol in transition: {symbol}')

            transitions.setdefault(source, {})
            transitions[source].setdefault(symbol, set()).add(target)

        original_index = {state: i for i, state in enumerate(states)}
        partition, _ = self._minimize_partition(states, alphabet, transitions, accept_states)

        representative_by_state = {}
        for block in partition:
            representative = min(block, key=self._state_sort_key)
            for state in block:
                representative_by_state[state] = representative

        representatives_in_order = [
            min(block, key=self._state_sort_key)
            for block in sorted(
                partition,
                key=lambda block: min((original_index[s] for s in block), default=0)
            )
        ]

        renamed_state_for_original = {}
        for i, rep in enumerate(representatives_in_order):
            renamed_state_for_original[rep] = self._rename_for_state(rep, original_index[rep])
            for state in [s for s in states if representative_by_state.get(s) == rep]:
                renamed_state_for_original[state] = renamed_state_for_original[rep]

        final_state_names = [renamed_state_for_original[rep] for rep in representatives_in_order]
        state_order = {name: i for i, name in enumerate(final_state_names)}

        alphabet_order = {symbol: i for i, symbol in enumerate(alphabet)}

        output_lines = []
        output_lines.append(' '.join(final_state_names))
        output_lines.append(' '.join(alphabet))
        output_lines.append(renamed_state_for_original[start_state])

        final_accept = []
        for state in states:
            if state in accept_states:
                name = renamed_state_for_original[state]
                if name not in final_accept:
                    final_accept.append(name)
        output_lines.append(' '.join(final_accept))

        edges = []
        for source in states:
            if representative_by_state.get(source) != source:
                continue
            source_name = renamed_state_for_original[source]
            for symbol in alphabet:
                targets = transitions.get(source, {}).get(symbol, set())
                if not targets:
                    continue
                for target in sorted(targets, key=self._state_sort_key):
                    target_name = renamed_state_for_original[target]
                    edges.append((source_name, symbol, target_name))

        edges.sort(key=lambda edge: (
            state_order[edge[0]],
            alphabet_order[edge[1]],
            state_order[edge[2]]
        ))

        for src, symbol, dst in edges:
            output_lines.append(f'{src} {symbol} {dst}')

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(output_lines) + '\n')
            
            
            
#python -m project --input project/input1.txt --output project/output1.txt --mini

