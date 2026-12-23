"""python3 bauen.py [Name,Name] [--nur=voll,pc,q]     BAU = Ordner für die Spielfassungen (vor dem Packen)"""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); import stage; sys.path[:0] = [stage.Q15]; sys.path.insert(0, HIER)
import stabbau
if __name__ == '__main__': stabbau.main()
