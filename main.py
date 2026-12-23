import pandas as pd
from argparse import ArgumentParser
from husfort.qplot import CPlotLines


def parse_args():
    arg_parser = ArgumentParser(description="Entry point of this program")
    arg_parser.add_argument("switch", type=str, choices=("all", "year", "plot"))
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
    df = pd.concat(dfs, axis=0, ignore_index=True)
    df["portfolios"] = pd.Categorical(df["portfolios"], categories=["open", "close", "dual"], ordered=True)
    df = df .sort_values(by=["portfolios", "tag"])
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


def plot(stra_type: str, tags: tuple):
    data: dict[str, pd.Series] = {}
    for tag in tags:
        src_file = f"data/rets_ALL.csim.{tag}.csv"
        src_data = pd.read_csv(src_file).set_index("trade_date")
        data[tag] = src_data[stra_type]
    df = pd.DataFrame(data)
    df["trade_year"] = df.index.map(lambda z: z[0:4])
    for trade_year, trade_year_ret in df.groupby(by="trade_year"):  # type: ignore
        trade_year: str
        trade_year_ret: pd.DataFrame
        trade_year_nav = (trade_year_ret[list(tags)] + 1).cumprod()

        artist = CPlotLines(
            plot_data=trade_year_nav,
            fig_name=f"{stra_type}_{trade_year}",
            fig_save_dir="data",
            fig_save_type="png",
            line_style=["-", "-."],
            line_color=["#4682B4", "#DC143C"],
        )
        artist.plot()
        artist.set_axis_x(xtick_spread=5, xtick_label_rotation=90, xgrid_visible=True)
        ymax, ymin = trade_year_nav.max().max(), trade_year_nav.min().min()
        d = ymax - ymin
        ylim = (ymin - d * 0.05, ymax + d * 0.05)
        artist.set_axis_y(ylim=ylim, ygrid_visible=True)
        artist.set_legend()
        artist.save_and_close()
        print(f"... {stra_type} @ {trade_year} plot")


if __name__ == "__main__":
    tags = ("main", "pro")
    args = parse_args()
    switch, stra_type = args.switch, args.type
    print(f"switch={switch},stra_type={stra_type}")

    if args.switch == "all":
        process_all(tags=tags)
    elif args.switch == "year":
        process_year(stra_type=stra_type, tags=tags)
    elif args.switch == "plot":
        plot(stra_type=stra_type, tags=tags)
