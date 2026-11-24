import streamlit as st

st.set_page_config(page_title="IframeTest", layout="wide")

st.iframe(
    "data:text/html,<script>window.parent.scrollTo=function(){};window.parent.console.log('iframe loaded');</script>",
    height=1,
)

st.write("Top")
for i in range(40):
    st.write(f"Line {i}")
if st.button("Click me"):
    st.write("Clicked")
st.write("Bottom")
