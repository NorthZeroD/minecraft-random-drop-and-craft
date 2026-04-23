from pathlib import Path
from pack_mcmeta import pack_mcmeta
from gen_loot_table import Generator
import sys, random, json


def is_data_dir(path: str) -> bool:
    p = Path(path)
    dirs = [
        p,
        p / "minecraft",
        p / "minecraft" / "loot_table",
        p / "minecraft" / "recipe",
    ]
    for d in dirs:
        if not d.is_dir():
            print(f"[ERROR] EXPECT A DIRECTORY: {d}")
            return False
    return True


def gen_datapack_structure(dst_dir: str, rng_seed: int):
    dst_datapack_root_dir = Path(dst_dir) / "random_drop"
    dst_dirs = dst_datapack_root_dir / "data" / "minecraft" / "loot_table" / "blocks"
    dst_dirs.mkdir(parents=True, exist_ok=True)
    pack_mcmeta["pack"]["description"] = f"random_drop\n{rng_seed}"
    with open(dst_datapack_root_dir / "pack.mcmeta", "wt") as f:
        f.write(json.dumps(pack_mcmeta, indent=2))


def main(src_data_dir: str, dst_dir: str, rng_seed: int):
    print(src_data_dir)
    if not is_data_dir(src_data_dir):
        exit(1)
    gen_datapack_structure(dst_dir, rng_seed)
    generator = Generator(src_data_dir, dst_dir)
    generator.run(rng_seed)


if __name__ == "__main__":
    dst_dir = "output"
    seed = random.randint(-2147483648, 2147483647)
    argv = sys.argv
    argc = len(sys.argv)
    if argc < 2:
        print("The path to 'data' directory is necessary")
        exit(1)
    if argc > 4:
        print("Too many arguments")
        exit(1)
    if argc >= 3:
        dst_dir = argv[2]
    if argc == 4:
        seed = int(argv[3])
    main(argv[1], dst_dir, seed)
    print(argv)
