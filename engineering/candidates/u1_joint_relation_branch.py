"""Combine the existing §83 relation consumer with §116 response composition."""
from .u1_relation_branch import RelationBranchPool
from .u1_joint_rule_response import JointRuleResponsePool

class JointRelationBranchPool(RelationBranchPool, JointRuleResponsePool):
    def profile_record(self):
        d=super().profile_record()
        d.update(parent_profile=d['profile'],profile='U1/G14-J/joint-relation-branch-v1',joint_relation_branch='exact §83 relation predicate on §116 candidate, no new future state')
        return d
