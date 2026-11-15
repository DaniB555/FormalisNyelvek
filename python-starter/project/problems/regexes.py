import argparse
import re

from project.problem import Problem


_LOG_HEAD = r"^[0-9-]+ [0-9:.]+ +([0-9]+) +([0-9]+) "
_COUNT_PATTERNS = [
    re.compile(r"^10-15 "),
    re.compile(r"^10-15 10:18:51\."),
    re.compile(r"^[0-9-]+ [0-9]+:[0-9]+:51\."),
    re.compile(_LOG_HEAD + r"[IDVEFAW] lowmemorykiller *:"),
    re.compile(r"^[0-9-]+ 10:18:51\.[0-9]+ +221 "),
    re.compile(_LOG_HEAD + r"E "),
    re.compile(_LOG_HEAD + r"W PackageManager *:"),
    re.compile(_LOG_HEAD + r"D .*ExoPlayer"),
    re.compile(_LOG_HEAD + r"[EW] .*\.java:[0-9]+"),
    re.compile(_LOG_HEAD + r"[IDVEFAW] [^:]+:.*Thread"),
]


class RegexProblem(Problem):

    def initialize_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument(
            "--rgx",
            type=int,
            help="Search the log file with regexes (task number 1-5).",
        )

    def is_chosen_problem(self, args):
        return args.rgx is not None

    def _count_matching_lines(self, lines):
        return [
            str(sum(1 for line in lines if pattern.search(line)))
            for pattern in _COUNT_PATTERNS
        ]

    def _find_error_java_files(self, lines):
        error_line = re.compile(_LOG_HEAD + r"E ")
        java_file = re.compile(r"([A-Za-z0-9_]+\.java):[0-9]+")

        result = []
        for line in lines:
            if error_line.search(line):
                result.extend(match.group(1) for match in java_file.finditer(line))
        return result

    def _find_process_ids(self, lines):
        log_line = re.compile(_LOG_HEAD)
        seen = set()
        result = []

        for line in lines:
            match = log_line.search(line)
            if match and match.group(1) not in seen:
                process_id = match.group(1)
                seen.add(process_id)
                result.append(process_id)

        return result

    def _find_most_errors(self, lines):
        error_line = re.compile(_LOG_HEAD + r"E ")
        error_counts = {}
        order = []

        for line in lines:
            match = error_line.search(line)
            if match:
                process_id = match.group(1)
                if process_id not in error_counts:
                    order.append(process_id)
                    error_counts[process_id] = 0
                error_counts[process_id] += 1

        if not order:
            return []

        best = order[0]
        for process_id in order:
            if error_counts[process_id] > error_counts[best]:
                best = process_id

        return [f"PID={best} ({error_counts[best]} errors)"]

    def _count_main_thread_errors(self, lines):
        main_thread_error = re.compile(
            r"^[0-9-]+ [0-9:.]+ +([0-9]+) +\1 E "
        )
        return [str(sum(1 for line in lines if main_thread_error.search(line)))]

    def run(self, args):
        if args.input is None:
            raise ValueError("An input file is required.")
        if args.output is None:
            raise ValueError("An output file is required.")

        with open(args.input, "r", encoding="utf-8") as input_file:
            lines = input_file.read().splitlines()

        tasks = {
            1: self._count_matching_lines,
            2: self._find_error_java_files,
            3: self._find_process_ids,
            4: self._find_most_errors,
            5: self._count_main_thread_errors,
        }

        if args.rgx not in tasks:
            raise ValueError(f"Unknown regex task number: {args.rgx}")

        result = tasks[args.rgx](lines)
        with open(args.output, "w", encoding="utf-8") as output_file:
            output_file.write("\n".join(result))
