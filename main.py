import pandas as pd
from argparse import ArgumentParser


def parse_args():
    arg_parser = ArgumentParser(description="Entry point of this program")
    arg_parser.add_argument("switch", type=str, choices=("all", "year"))
    arg_parser.add_argument(
        "-t",
        "--type",
        type=str,
        choices=("open", "close", "dual"),
        required=False,
        help="used only for switch == `year`",
        default="open",
    )
    args = arg_parser.parse_args()
    return args


def _reformat_df(df: pd.DataFrame):
    indicators = ["hpr", "retAnnual", "volAnnual", "mdd"]
    df[indicators] = (df[indicators] * 1e2).round(2)

    indicators = ["retMean", "retStd"]
    df[indicators] = (df[indicators] * 1e4).round(2)

    indicators = ["sharpe", "calmar", "score"]
    df[indicators] = df[indicators].round(2)
    return


def process_all(tags: tuple):
    dfs: list[pd.DataFrame] = []
    for tag in tags:
        src_file = f"data/summary.csim.{tag}.csv"
        src_data = pd.read_csv(src_file)
        src_data["tag"] = tag
        dfs.append(src_data)
    df = pd.concat(dfs, axis=0, ignore_index=True).sort_values(by=["portfolios", "tag"])
    _reformat_df(df=df)
    print(df)
    df.to_csv("data/report_all.csv", index=False, float_format="%.2f")
    return


def process_year(stra_type: str, tags: tuple):
    dfs: list[pd.DataFrame] = []
    for tag in tags:
        src_file = f"data/summary_year_{stra_type}.csim.{tag}.csv"
        src_data = pd.read_csv(src_file)
        src_data["score"] = src_data[["sharpe", "calmar"]].sum(axis=1)
        src_data["tag"] = tag
        dfs.append(src_data)
    df = pd.concat(dfs, axis=0, ignore_index=True).sort_values(by=["year", "tag"])
    _reformat_df(df=df)
    print(df)
    df.to_csv(f"data/report_year_{stra_type}.csv", index=False, float_format="%.2f")


if __name__ == "__main__":
    tags = ("main", "pro")
    args = parse_args()
    switch, stra_type = args.switch, args.type
    print(f"switch={switch},stra_type={stra_type}")

    if args.switch == "all":
        process_all(tags=tags)
    elif args.switch == "year":
        process_year(stra_type=stra_type, tags=tags)
