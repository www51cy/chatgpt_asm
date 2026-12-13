"""Independent §173-derived candidate; not authorized for whole-machine runs."""
from .u1_waiting_source_writer import WaitingSourceWriterPool
from .u1_effective_source_inheritance import effective_source_address
from .u1_source_phase_transport import refine_scope


class SourcePhasePool(WaitingSourceWriterPool):
    def _scope(self, node, source):
        pair = super()._scope(node, source)
        return refine_scope(self, pair, node, source, effective_source_address)

    def profile_record(self):
        record = super().profile_record()
        record["source_phase_transport"] = (
            "refine vacant unreserved program writes by authenticated source word phase; "
            "retain inherited reserved writes and all other scope decisions"
        )
        return record
