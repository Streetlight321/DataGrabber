def main():
    import altair as alt
    import pandas as pd
    import streamlit as st

    # -----------------------
    # Data: Supabase → DataFrames
    # -----------------------
    def pull_data():
        """Pull data from Supabase and return as a DataFrame."""
        from supabase import create_client
        import os
        import pandas as pd
        import dotenv

        dotenv.load_dotenv()
        SUPABASE_URL: str = os.getenv("SUPABASE_URL")
        SUPABASE_KEY: str = os.getenv("SUPABASE_KEY")

        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

        comex_copper = supabase.table("comex_copper").select("*").execute().data
        lme_aluminum = supabase.table("lme_aluminum").select("*").execute().data
        lme_copper = supabase.table("lme_copper").select("*").execute().data
        lme_zinc = supabase.table("lme_zinc").select("*").execute().data

        df_comex = pd.DataFrame(comex_copper)
        df_aluminum = pd.DataFrame(lme_aluminum)
        df_copper = pd.DataFrame(lme_copper)
        df_zinc = pd.DataFrame(lme_zinc)

        return df_comex, df_aluminum, df_copper, df_zinc

    df_comex, df_aluminum, df_copper, df_zinc = pull_data()

    # -----------------------
    # App config
    # -----------------------
    st.set_page_config(page_title="Metals Dashboard", layout="wide")
    st.title("Metals Market Dashboard")

    # --------------------------------------
    # Normalize + Combine into one DataFrame
    # --------------------------------------
    datasets = {
        "COMEX Copper": df_comex,
        "LME Aluminum": df_aluminum,
        "LME Copper": df_copper,
        "LME Zinc": df_zinc,
    }

    frames = []
    for metal_name, d in datasets.items():
        d = d.copy()
        # Ensure required columns exist and types are correct
        d["date"] = pd.to_datetime(d["date"], errors="coerce")
        # Keep only the columns we need (and any extras if present)
        cols = [c for c in ["date", "low", "high", "last"] if c in d.columns]
        d = d[cols].dropna(subset=["date", "last"])
        d["Metal"] = metal_name
        frames.append(d)

    df_all = pd.concat(frames, ignore_index=True)
    df_all = df_all.sort_values(["Metal", "date"])

    # -----------------------
    # 1) Line chart (all metals)
    # -----------------------
    st.subheader("Prices Over Time (Last Price)")
    line_chart = (
        alt.Chart(df_all)
        .mark_line()
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("last:Q", title="Price"),
            color=alt.Color("Metal:N", title="Metal"),
            tooltip=[
                alt.Tooltip("date:T", title="Date"),
                alt.Tooltip("Metal:N", title="Metal"),
                alt.Tooltip("last:Q", title="Last Price"),
            ],
        )
        .properties(height=450)
        .interactive()
    )
    st.altair_chart(line_chart, use_container_width=True)

    # -------------------------------------------
    # 2) Quarter-to-Quarter change (all the metals)
    # -------------------------------------------
    st.subheader("Quarter-to-Quarter Change (%)")
    # Quarterly last value per metal (quarter-end)
    df_q = (
        df_all[["date", "Metal", "last"]]
        .set_index("date")
        .groupby("Metal")
        .resample("Q")["last"]
        .last()
        .reset_index()
        .rename(columns={"last": "QuarterEndLast"})
    )

    # QoQ % change per metal
    df_q["QoQ %"] = (
        df_q.groupby("Metal")["QuarterEndLast"].pct_change() * 100.0
    )

    # Pivot into a quarter x metal table
    qoq_pivot = (
        df_q.pivot(index="date", columns="Metal", values="QoQ %")
        .sort_index()
        .round(2)
    )

    st.caption("Computed from quarter-end closes (last available price in each quarter).")
    st.dataframe(qoq_pivot, use_container_width=True)

    # -----------------------
    # 3) Raw data at the end
    # -----------------------
    st.subheader("Raw Data")
    with st.expander("View Combined Raw Data"):
        st.dataframe(
            df_all.sort_values(["Metal", "date"], ascending=[True, False]),
            use_container_width=True,
        )

    with st.expander("View Raw Data by Market"):
        for metal_name, d in datasets.items():
            d = d.copy()
            d["date"] = pd.to_datetime(d["date"], errors="coerce")
            d = d.dropna(subset=["date"])
            st.markdown(f"**{metal_name}**")
            st.dataframe(d.sort_values("date", ascending=False), use_container_width=True)
            st.markdown("---")


if __name__ == "__main__":
    main()
