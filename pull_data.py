def pull_data():
    """Pull data from Supabase and return as a DataFrame."""
    from supabase import create_client, Client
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
    
    df_comex['date'] = pd.to_datetime(df_comex['date'])
    df_aluminum['date'] = pd.to_datetime(df_aluminum['date'])
    df_copper['date'] = pd.to_datetime(df_copper['date'])
    df_zinc['date'] = pd.to_datetime(df_zinc['date'])

    return df_comex, df_aluminum, df_copper, df_zinc