# Molecular Docking Script
from pathlib import Path
import sys
import subprocess
    
def prep():
    receptors = list(Path.cwd().glob("*.pdb"))
    ligands = list(Path.cwd().glob("*.sdf"))
    prepared_receptors = []
    prepared_ligands = []

    for rf in receptors:
        
        subprocess.run([
            sys.executable,
            "-m",
            "meeko.cli.mk_prepare_receptor",
            "--read_pdb", str(rf),
            "-o", rf.stem,
            "-p"
        ], check=True)
        
        prepared_receptors.append(f"{rf.stem}.pdbqt")

    print(prepared_receptors)
    print("-" * 100)

    for lf in ligands:
        try:
            subprocess.run([
                sys.executable,
                "-m",
                "meeko.cli.mk_prepare_ligand",
                "-i", str(lf),
                "-o", f"{lf.stem}.pdbqt"
            ], check=True)
            prepared_ligands.append(f"{lf.stem}.pdbqt")
            print(f"{lf.name} prepared successfully")
        except subprocess.CalledProcessError:
            print(f"{lf.name} FAILED during ligand preparation")

    print(prepared_ligands)
    print("-" * 100)

    return prepared_receptors, prepared_ligands
    
def dock(prepared_receptors, prepared_ligands):
    grid_box = {}
    gridfile = input("What is the file name of the grid box/es?:")
    
    with open(gridfile, "r") as f:
        for line in f:
            parts = line.split()
            receptor_name = parts[0]
            center_x, center_y, center_z, size_x, size_y, size_z = parts[1:]
            grid_box[receptor_name] = {
                "center_x": center_x,
                "center_y": center_y,
                "center_z": center_z,
                "size_x": size_x,
                "size_y": size_y,
                "size_z": size_z
            }
    
    vina_path = Path.cwd() / "vina.exe"
    
    if vina_path.exists():
        pass
    else:
        print("vina.exe was not found in the current directory.")
        return
        
    results = []
    
    for pr in prepared_receptors:
        receptor_name = Path(pr).stem
        box = grid_box[receptor_name]
        
        for pl in prepared_ligands:
            output_name = f"{Path(pr).stem}_{Path(pl).stem}_out.pdbqt"
            log_name = f"{Path(pr).stem}_{Path(pl).stem}.log"

            print(f"Docking {pr} vs {pl}...")
            
            result = subprocess.run([
                "vina.exe",
                "--receptor", str(pr),
                "--ligand", str(pl),
                "--center_x", box["center_x"],
                "--center_y", box["center_y"],
                "--center_z", box["center_z"],
                "--size_x", box["size_x"],
                "--size_y", box["size_y"],
                "--size_z", box["size_z"],
                "--out", output_name,
            ], check=True, capture_output=True, text=True)
            
            energy = None
            for line in result.stdout.splitlines():
                parts = line.split()
                if len(parts) >=2 and parts[0] == "1":
                    energy = parts[1]
                    break
            
            results.append((Path(pr).stem, Path(pl).stem, energy))

    with open("docking_results.txt", "w") as f:
        f.write(f"{'Receptor':<15}{'Ligand':<20}{'BindingEnergy':<15}\n")
        for receptor, ligand, energy in results:
            f.write(f"{receptor:<15}{ligand:<20}{energy:<15}\n")

    # Use this instead for .csv output file
    #with open("docking_results.csv", "w") as f:
    #    f.write("Receptor,Ligand,BindingEnergy\n")
    #
    #    for receptor, ligand, energy in results:
    #        f.write(f"{receptor},{ligand},{energy}\n")

    print("Results written in 'docking_results.txt'")
    
prepared_receptors, prepared_ligands = prep()
dock(prepared_receptors, prepared_ligands)
