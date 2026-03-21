from env.lane import Lane
import random


class LaneGraph:

    def __init__(self, cx, cy):

        self.cx = cx
        self.cy = cy

        self.lanes = []

        self.build_graph()

    def build_graph(self):

        cx = self.cx
        cy = self.cy

        lane_w = 65

        # lane centers
        outer = 97
        inner = 32

        # SOUTH → NORTH
        s0 = Lane((cx-outer, cy+400),(cx-outer, cy-400),"S0")
        s1 = Lane((cx-inner, cy+400),(cx-inner, cy-400),"S1")

        # NORTH → SOUTH
        n0 = Lane((cx+outer, cy-400),(cx+outer, cy+400),"N0")
        n1 = Lane((cx+inner, cy-400),(cx+inner, cy+400),"N1")

        # WEST → EAST
        w0 = Lane((cx - 520, cy - outer), (cx + 520, cy - outer), "W0")
        w1 = Lane((cx - 520, cy - inner), (cx + 520, cy - inner), "W1")

        # EAST → WEST
        e0 = Lane((cx + 520, cy + outer), (cx - 520, cy + outer), "E0")
        e1 = Lane((cx + 520, cy + inner), (cx - 520, cy + inner), "E1")

        self.lanes = [s0,s1,n0,n1,w0,w1,e0,e1]

        # connect lanes
        s0.connect(w0)
        s0.connect(n0)
        s0.connect(e0)

        s1.connect(w1)
        s1.connect(n1)
        s1.connect(e1)

        n0.connect(e0)
        n0.connect(s0)
        n0.connect(w0)

        n1.connect(e1)
        n1.connect(s1)
        n1.connect(w1)

        w0.connect(n0)
        w0.connect(e0)
        w0.connect(s0)

        w1.connect(n1)
        w1.connect(e1)
        w1.connect(s1)

        e0.connect(s0)
        e0.connect(w0)
        e0.connect(n0)

        e1.connect(s1)
        e1.connect(w1)
        e1.connect(n1)

    def random_lane(self):
        return random.choice(self.lanes)