import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1])
try: ok=pcbnew.ImportSpecctraSES(b, sys.argv[2])
except TypeError: ok=pcbnew.ImportSpecctraSES(sys.argv[2])
print('import',ok)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[3])
