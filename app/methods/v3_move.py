"""V3 uses NTFS Move exclusively. The shared engine owns locking and verification."""


class V3Move:
    label = 'V3'
    supports_move = True
    hybrid = False

    @staticmethod
    def prefers_move(links, path, policy=None):
        return True

    @staticmethod
    def apply(run, progress):
        return run.move_candidate(progress)
