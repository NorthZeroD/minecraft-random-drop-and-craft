from pathlib import Path
import json, random, sys, copy


def get_json_paths(dir: Path) -> list[Path]:
    json_paths = list(dir.rglob("*.json"))
    return json_paths


def get_names_from_paths(paths: list[Path]) -> list[str]:
    names: list[str] = [path.name for path in paths]
    random.shuffle(names)
    return names


def get_random_list(src: list) -> list:
    dst = copy.deepcopy(src)
    random.shuffle(dst)
    return dst


def delete_conditions_in_entries(entries: list[dict]):
    for entry in entries:
        entry.pop("conditions", None)
        if "children" in entry:
            delete_conditions_in_entries(entry["children"])


def delete_conditions_in_pools(pools: list[dict]):
    for pool in pools:
        pool.pop("conditions", None)
        delete_conditions_in_entries(pool["entries"])


def process_loot_table(loot_table: dict) -> bool:
    if not "pools" in loot_table:
        return False
    delete_conditions_in_pools(loot_table["pools"])
    return True


class Generator:
    def __init__(self, src_data_dir: str, dst_dir: str = "output") -> None:
        self.src_data_dir = Path(src_data_dir)
        self.dst_dir = Path(dst_dir)

    def run(self, rng_seed: int = 42):
        self._init(rng_seed)
        have_no_pools_block_json_names = []

        for block_json_name in self.block_json_names:
            src_json_path = self.src_blocks_dir / block_json_name
            dst_json_path = self.dst_blocks_dir / self.map_bjn_to_bjn[block_json_name]
            with open(src_json_path, "rt") as f_src_block:
                j: dict = json.loads(f_src_block.read())
                have_pools = process_loot_table(j)
                if not have_pools:
                    print(f"[NO POOLS] {dst_json_path} -> {src_json_path}")
                    have_no_pools_block_json_names.append(block_json_name)
                with open(dst_json_path, "wt") as f_dst_block:
                    f_dst_block.write(json.dumps(j, indent=2))

        index_of_chest_json_path = 0
        for block_json_name in have_no_pools_block_json_names:
            src_json_path = self.random_src_json_paths[index_of_chest_json_path]
            index_of_chest_json_path += 1
            dst_json_path = self.dst_blocks_dir / self.map_bjn_to_bjn[block_json_name]
            with open(src_json_path, "rt") as f_src_block:
                j: dict = json.loads(f_src_block.read())
                have_pools = process_loot_table(j)
                if not have_pools:
                    raise KeyError(
                        f"[STILL NO POOLS] {dst_json_path} -> {src_json_path}"
                    )
                with open(dst_json_path, "wt") as f_dst_block:
                    f_dst_block.write(json.dumps(j, indent=2))

    def _init(self, rng_seed: int):
        self.rng_seed = rng_seed
        random.seed(rng_seed)

        self.block_json_names = get_names_from_paths(
            get_json_paths(self.src_loot_table_dir / "blocks")
        )

        rblock_names = get_random_list(self.block_json_names)
        self.map_bjn_to_bjn = dict(zip(self.block_json_names, rblock_names))

        self.src_chest_json_paths = get_json_paths(self.src_loot_table_dir / "chests")

        self.random_src_json_paths = get_random_list(self.src_chest_json_paths)

    @property
    def src_loot_table_dir(self):
        return self.src_data_dir / "minecraft" / "loot_table"

    @property
    def src_blocks_dir(self):
        return self.src_loot_table_dir / "blocks"

    @property
    def dst_datapack_root_dir(self):
        return self.dst_dir / "random_drop"

    @property
    def dst_data_dir(self):
        return self.dst_datapack_root_dir / "data"

    @property
    def dst_loot_table_dir(self):
        return self.dst_data_dir / "minecraft" / "loot_table"

    @property
    def dst_blocks_dir(self):
        return self.dst_loot_table_dir / "blocks"


if __name__ == "__main__":
    print(
        get_names_from_paths(
            get_json_paths(
                Path(
                    "/home/nzd/hmcl/.minecraft/versions/26.1.2/data/minecraft/loot_table/chests"
                )
            )
        )
    )
