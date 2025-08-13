import pandas as pd
import streamlit as st


def init_session():
        #config
    if 'config' not in st.session_state:
        st.session_state['config'] = None

    if 'data' not in st.session_state:
        st.session_state['data'] = None


    if 'PriceFilterState' not in st.session_state:
        st.session_state['PriceFilterState'] = False


    