Prerequisites:

Install the following:
RdKit, Gemmi, Meeko, SciPy, NumPy, OpenBabel

AutoDock Vina as "vina.exe" in cwd

grid box file containing coordinates and size for all proteins in format:
protein x y z l w h
  where:
  protein = protein stem name
  x = x coordinate
  y = y coordinate
  z = z coordinate
  l = length
  w = width
  h = height

  All entries by "\n" and all data per entry separated by " ".
