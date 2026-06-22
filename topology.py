class Node:
    def __init__(self, id, parentId, childIds, cluster):
        self.id = id
        self.parentId = parentId
        self.childIds = childIds[:] if childIds is not None else []
        self.cluster = cluster

        self.total_count = 0
        self.pending_count = 0
        self.pending_topology = 0
        self.topology_result = {}

    # This method is automatically invoked when a message arrives.
    def receiveMessage(self, fromId:int, message:str):
        if message == "count":
            self.handle_count_request()
        
        elif message == "topology":
            self.handle_topology_request()

        elif message.startswith("count_response"):
            self.handle_count_response(message)
        
        elif message.startswith("topology_response"):
            self.handle_topology_response(fromId, message)

    def handle_count_request(self):
        # root node should pring the count if it has no children
        if not self.childIds:
            result = 1
            if self.parentId == -1:
                print(result)
            else:
                # leaf node should return count_response
                self.cluster.sendAsyncMessage(self.parentId, f"count_response:{result}", self.id)
            return
        
        self.pending_count = len(self.childIds)
        self.total_count = 1

        for child in self.childIds:
            self.cluster.sendAsyncMessage(child, "count", self.id)

    def handle_count_response(self, message: str):
        child_count = int(message.split(":")[1])

        self.total_count += child_count
        self.pending_count -= 1

        if self.pending_count == 0:
            if self.parentId == -1:
                print(self.total_count)
            else:
                self.cluster.sendAsyncMessage(self.parentId, f"count_response:{self.total_count}", self.id)


    def handle_topology_request(self):
        if not self.childIds:
            if self.parentId == -1:
                print(self.id)
            else:
                self.cluster.sendAsyncMessage(self.parentId, f"topology_response:{self.id}", self.id)
            return

        self.pending_topology = len(self.childIds)
        self.topology_result = {}

        for child in self.childIds:
            self.cluster.sendAsyncMessage(child, "topology", self.id)
            
    def handle_topology_response(self, fromId:int, message: str):
        topology = message.split(":")[1]

        self.topology_result[fromId] = topology
        self.pending_topology -= 1

        if self.pending_topology == 0:
            child_topologies = [self.topology_result[child] for child in self.childIds]
            topology_result = ",".join(child_topologies)
            result = f"{self.id}({topology_result})"

            if self.parentId == -1:
                print(result)
            else:
                self.cluster.sendAsyncMessage(self.parentId, f"topology_response:{result}", self.id)


class Cluster:
    def __init__(self, rootId):
        self.nodes = {}
        self.rootId = rootId

    def addNode(self, id, parentId, childIds):
        self.nodes[id] = Node(id, parentId, childIds, self)

    def sendAsyncMessage(self, targetId, message, fromId):
        """
        Provided API to simulate the process of sending a message to a target node
        asynchronously.
        """
        targetNode = self.nodes.get(targetId)
        if targetNode is not None:
            targetNode.receiveMessage(fromId, message)

    @staticmethod
    def main():
        Cluster.test1()
        Cluster.test2()
        Cluster.test3()
        Cluster.test4()

    @staticmethod
    def test1():
        print("================= Test 1 ===================")
        # Cluster topology:
        #
        #        1
        #      /   \
        #     2     3
        #    /     / \
        #   4     5   6
        #               \
        #                7
        cluster = Cluster(1)
        cluster.addNode(1, -1, [2, 3])
        cluster.addNode(2, 1, [4])
        cluster.addNode(3, 1, [5, 6])
        cluster.addNode(4, 2, [])
        cluster.addNode(5, 3, [])
        cluster.addNode(6, 3, [7])
        cluster.addNode(7, 6, [])

        print("--- Triggering Node Count ---")
        cluster.sendAsyncMessage(cluster.rootId, "count", -1)
        # Expected: 7

        print("\n--- Triggering Topology Reconstruction ---")
        cluster.sendAsyncMessage(cluster.rootId, "topology", -1)
        # Expected: "1(2(4),3(5,6(7)))"

    @staticmethod
    def test2():
        print("\n================= Test 2 ===================")
        # Cluster topology:
        #               1
        #          /    |    \
        #        2      3      4
        #      /  \     |   /  |  \
        #     5    6    7  8   9  10
        #    /          |      |
        #   11          12     13
        #                     /  \
        #                   14    15
        cluster = Cluster(1)
        cluster.addNode(1, -1, [2, 3, 4])
        cluster.addNode(2, 1, [5, 6])
        cluster.addNode(3, 1, [7])
        cluster.addNode(4, 1, [8, 9, 10])
        cluster.addNode(5, 2, [11])
        cluster.addNode(6, 2, [])
        cluster.addNode(7, 3, [12])
        cluster.addNode(8, 4, [])
        cluster.addNode(9, 4, [13])
        cluster.addNode(10, 4, [])
        cluster.addNode(11, 5, [])
        cluster.addNode(12, 7, [])
        cluster.addNode(13, 9, [14, 15])
        cluster.addNode(14, 13, [])
        cluster.addNode(15, 13, [])

        print("--- Triggering Node Count ---")
        cluster.sendAsyncMessage(cluster.rootId, "count", -1)
        # Expected: 15

        print("\n--- Triggering Topology Reconstruction ---")
        cluster.sendAsyncMessage(cluster.rootId, "topology", -1)
        # Expected: "1(2(5(11),6),3(7(12)),4(8,9(13(14,15)),10))"

    @staticmethod
    def test3():
        print("\n================= Test 3 ===================")
        # Cluster topology: Single node (100)
        cluster = Cluster(100)
        cluster.addNode(100, -1, [])

        print("--- Triggering Node Count ---")
        cluster.sendAsyncMessage(cluster.rootId, "count", -1)
        # Expected: 1

        print("\n--- Triggering Topology Reconstruction ---")
        cluster.sendAsyncMessage(cluster.rootId, "topology", -1)
        # Expected: "100"

    @staticmethod
    def test4():
        print("\n================= Test 4 ===================")
        # Cluster topology:
        # 10 -> 20 -> 30 -> 40 -> 50
        cluster = Cluster(10)
        cluster.addNode(10, -1, [20])
        cluster.addNode(20, 10, [30])
        cluster.addNode(30, 20, [40])
        cluster.addNode(40, 30, [50])
        cluster.addNode(50, 40, [])

        print("--- Triggering Node Count ---")
        cluster.sendAsyncMessage(cluster.rootId, "count", -1)
        # Expected: 5

        print("\n--- Triggering Topology Reconstruction ---")
        cluster.sendAsyncMessage(cluster.rootId, "topology", -1)
        # Expected: "10(20(30(40(50))))"


if __name__ == "__main__":
    Cluster.main()