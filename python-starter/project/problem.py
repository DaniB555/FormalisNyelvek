import argparse

class Problem(object):

    def __init__(self):
        pass

    def initialize_parser(self, parser: argparse.ArgumentParser):
        """
        Initialize the parser with the necessary arguments.
        Subclasses override this to register their CLI flags.
        """
        return None

    def is_chosen_problem(self, args):
        """
        Return True when the current CLI arguments select this problem.
        Base implementation leaves the problem unselected.
        """
        return False

    def run(self, args):
        """
        Run the problem.
        Subclasses must override this method with the actual algorithm.
        """
        raise NotImplementedError("A problem implementation must override run().")
