from typing import List, Optional

class SocialNetwork:
    def __init__(self, ):
        self.follows = set()
        self.snapshots = []

    def follow(self, followerId: int, followeeId: int) -> None:
        self.follows.add((followerId, followeeId))

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows.discard((followerId, followeeId))

    def createSnapshot(self, ) -> int:
        self.snapshots.append(set(self.follows))
        return len(self.snapshots) - 1

    def isFollowing(self, followerId: int, followeeId: int, snapId: int) -> bool:
        if snapId >= len(self.snapshots):
            return False

        return (followerId, followeeId) in self.snapshots[snapId]

    def getFollowers(self, userId: int, snapId: int) -> List[int]:
        if snapId >= len(self.snapshots):
            return []

        followers = []

        for follower, followee in self.snapshots[snapId]:
            if followee == userId:
                followers.append(follower)
        
        return followers

    def getFollowees(self, userId: int, snapId: int) -> List[int]:
        if snapId >= len(self.snapshots):
            return []

        followees = []

        for follower, followee in self.snapshots[snapId]:
            if follower == userId:
                followees.append(followee)
        
        return followees
    

from collections import Counter, defaultdict

class SocialNetwork2:
    def __init__(self):
        self.follows = set()
        self.snapshots = []

    def follow(self, followerId: int, followeeId: int) -> None:
        self.follows.add((followerId, followeeId))

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows.discard((followerId, followeeId))

    def createSnapshot(self) -> int:
        snap = defaultdict(set)

        for follower, followee in self.follows:
            snap[follower].add(followee)

        self.snapshots.append(dict(snap))
        return len(self.snapshots) - 1

    def isFollowing(self, followerId: int, followeeId: int, snapId: int) -> bool:
        if snapId < 0 or snapId >= len(self.snapshots):
            return False

        return followeeId in self.snapshots[snapId].get(followerId, set())

    def getFollowees(self, userId: int, snapId: int) -> List[int]:
        if snapId < 0 or snapId >= len(self.snapshots):
            return []

        return list(self.snapshots[snapId].get(userId, set()))

    def getFollowers(self, userId: int, snapId: int) -> List[int]:
        if snapId < 0 or snapId >= len(self.snapshots):
            return []

        followers = []

        for follower, followees in self.snapshots[snapId].items():
            if userId in followees:
                followers.append(follower)

        return sorted(followers)

    def recommendUsers(self, userId: int, snapId: int, k: int) -> List[int]:
        followees = set(self.getFollowees(userId, snapId))
        scores = Counter()

        for followee in followees:
            for candidate in self.getFollowees(followee, snapId):
                if candidate != userId and candidate not in followees:
                    scores[candidate] += 1

        ranked = sorted(scores.keys(), key=lambda x: (-scores[x], x))
        return ranked[:k]


if __name__ == "__main__":
    import unittest


    class TestSocialNetwork(unittest.TestCase):
        def test_snapshot_captures_current_follows(self):
            network = SocialNetwork()
            network.follow(1, 2)
            network.follow(3, 2)

            snap_id = network.createSnapshot()

            self.assertTrue(network.isFollowing(1, 2, snap_id))
            self.assertTrue(network.isFollowing(3, 2, snap_id))
            self.assertFalse(network.isFollowing(2, 1, snap_id))
            self.assertCountEqual(network.getFollowers(2, snap_id), [1, 3])
            self.assertEqual(network.getFollowees(1, snap_id), [2])

        def test_snapshot_is_immutable_after_changes(self):
            network = SocialNetwork()
            network.follow(1, 2)
            first_snap = network.createSnapshot()

            network.unfollow(1, 2)
            network.follow(1, 3)
            second_snap = network.createSnapshot()

            self.assertTrue(network.isFollowing(1, 2, first_snap))
            self.assertFalse(network.isFollowing(1, 3, first_snap))
            self.assertFalse(network.isFollowing(1, 2, second_snap))
            self.assertTrue(network.isFollowing(1, 3, second_snap))

        def test_invalid_snapshot_returns_empty_results(self):
            network = SocialNetwork()
            network.follow(1, 2)
            network.createSnapshot()

            self.assertFalse(network.isFollowing(1, 2, snapId=99))
            self.assertEqual(network.getFollowers(2, snapId=99), [])
            self.assertEqual(network.getFollowees(1, snapId=99), [])


    class TestSocialNetwork2(unittest.TestCase):
        def test_snapshot_captures_current_follows(self):
            network = SocialNetwork2()
            network.follow(1, 2)
            network.follow(3, 2)

            snap_id = network.createSnapshot()

            self.assertTrue(network.isFollowing(1, 2, snap_id))
            self.assertTrue(network.isFollowing(3, 2, snap_id))
            self.assertFalse(network.isFollowing(2, 1, snap_id))
            self.assertEqual(network.getFollowers(2, snap_id), [1, 3])
            self.assertEqual(network.getFollowees(1, snap_id), [2])

        def test_snapshot_is_immutable_after_changes(self):
            network = SocialNetwork2()
            network.follow(1, 2)
            first_snap = network.createSnapshot()

            network.unfollow(1, 2)
            network.follow(1, 3)
            second_snap = network.createSnapshot()

            self.assertTrue(network.isFollowing(1, 2, first_snap))
            self.assertFalse(network.isFollowing(1, 3, first_snap))
            self.assertFalse(network.isFollowing(1, 2, second_snap))
            self.assertTrue(network.isFollowing(1, 3, second_snap))

        def test_invalid_snapshot_returns_empty_results(self):
            network = SocialNetwork2()
            network.follow(1, 2)
            network.createSnapshot()

            self.assertFalse(network.isFollowing(1, 2, snapId=99))
            self.assertEqual(network.getFollowers(2, snapId=99), [])
            self.assertEqual(network.getFollowees(1, snapId=99), [])

        def test_recommend_users_uses_friends_of_friends(self):
            network = SocialNetwork2()
            network.follow(1, 2)
            network.follow(1, 3)
            network.follow(2, 4)
            network.follow(3, 4)
            network.follow(3, 5)

            snap_id = network.createSnapshot()

            self.assertEqual(network.recommendUsers(1, snap_id, k=2), [4, 5])

        def test_recommend_users_excludes_self_and_existing_followees(self):
            network = SocialNetwork2()
            network.follow(1, 2)
            network.follow(2, 1)
            network.follow(2, 3)
            network.follow(1, 3)

            snap_id = network.createSnapshot()

            self.assertEqual(network.recommendUsers(1, snap_id, k=3), [])


    unittest.main()
