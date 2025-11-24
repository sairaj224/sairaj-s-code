import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
st.set_page_config(page_title="DataViz Studio", layout="wide")
st.title("📊 CSV Graph Visualizer")

if 'dark_mode_setting' not in st.session_state: st.session_state.dark_mode_setting =True

def applyCustomTheme(is_dark):
    if is_dark:
        plt.style.use('dark_background')
        st.markdown("""
            <style>
            .stApp {
                background-color: #0E1117;
                color: #FAFAFA;
            }
            .stButton>button {
                background-color: #4F8BF9;
                color: white;
            }
            </style>
        """, unsafe_allow_html=True)
    else:
        plt.style.use('default')
        st.markdown("""
            <style>
            .stApp {
                background-color: #FFFFFF;
                color: #31333F;
            }
            .stButton>button {
                background-color: #4F8BF9;
                color: white;
            }
            </style>
        """, unsafe_allow_html=True)

with st.sidebar:
    st.header("Settings")
    toggle_val = st.toggle("Dark Mode", value=st.session_state.dark_mode_setting, key="theme_switch")

    if toggle_val !=st.session_state.dark_mode_setting:
        st.session_state.dark_mode_setting = toggle_val
        st.rerun()

applyCustomTheme(st.session_state.dark_mode_setting)
st.sidebar.write(f"**Current theme:** {'🌙 Dark' if st.session_state.dark_mode_setting else '☀️ Light'}")

st.header("Data Upload")
uploadedFile = st.file_uploader("Upload a CSV file", type=["csv"])

if "my_data" not in st.session_state:st.session_state.my_data = None
if "file_name_var" not in st.session_state:st.session_state.file_name_var = None

if uploadedFile:
    try:
        st.session_state.my_data =pd.read_csv(uploadedFile)
        st.session_state.file_name_var =uploadedFile.name
        st.success(f"✅ Successfully loaded: {uploadedFile.name}")
        st.write(f"**Dataset shape:** {st.session_state.my_data.shape}")
        
        with st.expander("📋 Data Preview"):
            st.dataframe(st.session_state.my_data.head())
            
    except Exception as err:
        st.error(f"❌ Failed to read CSV: {err}")

st.header("Graph Configuration")

if st.session_state.my_data is not None:
    column_list = list(st.session_state.my_data.columns)
    colA, colB = st.columns(2)
    with colA:
        selected_graph = st.selectbox("Select graph type", ["bar", "line", "scatter", "pie", "histogram", "heatmap"],help="Choose the type of visualization")
    with colB:
        if selected_graph == "heatmap":
            defaultColorSetting = "coolwarm"
        else:
            defaultColorSetting = "#1f77b4" if st.session_state.dark_mode_setting else "#3366cc"
            
        color_input = st.text_input("Graph color or colormap", value=defaultColorSetting,help="For single color: 'red', '#ff0000'. For colormaps: 'viridis', 'coolwarm'")
    st.subheader("Data Mapping")
    x_col = None
    y_col = None
    
    if selected_graph in ["bar", "line", "scatter"]:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis column", column_list, key="x_select")
        with col2:
            y_col = st.selectbox("Y-axis column", column_list, key="y_select")
    elif selected_graph == "histogram":
        x_col = st.selectbox("Column for distribution", column_list)
    elif selected_graph == "pie":
        x_col = st.selectbox("Column for pie chart", column_list)
    elif selected_graph == "heatmap":
        st.info("🔍 Heatmap will automatically use all numeric columns for correlation analysis")
    st.header("Visualization")
    if st.button("🚀 Generate Graph", type="primary"):
        if st.session_state.dark_mode_setting:
            plt.style.use('dark_background')
            textColor = 'white'
        else:
            plt.style.use('default')
            textColor = 'black'
            
        fig, ax_plot = plt.subplots(figsize=(10, 6))
        code_output = ""
        try:
            data_df = st.session_state.my_data
            fname = st.session_state.file_name_var  
            if selected_graph == "bar":
                ax_plot.bar(data_df[x_col].astype(str), data_df[y_col], color=color_input)
                ax_plot.set_xlabel(x_col, color=textColor)
                ax_plot.set_ylabel(y_col, color=textColor)
                ax_plot.set_title(f'Bar Chart: {y_col} vs {x_col}', color=textColor)
                ax_plot.tick_params(axis='x', rotation=45, colors=textColor)
                ax_plot.tick_params(axis='y', colors=textColor)
                code_output = f"""import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('{fname}')
plt.figure(figsize=(10, 6))
plt.bar(df['{x_col}'], df['{y_col}'], color='{color_input}')
plt.xlabel('{x_col}')
plt.ylabel('{y_col}')
plt.title('Bar Chart: {y_col} vs {x_col}')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()"""
            elif selected_graph=="line":
                ax_plot.plot(data_df[x_col], data_df[y_col], color=color_input, marker='o', linewidth=2)
                ax_plot.set_xlabel(x_col, color=textColor)
                ax_plot.set_ylabel(y_col, color=textColor)
                ax_plot.set_title(f'Line Chart: {y_col} vs {x_col}', color=textColor)
                ax_plot.grid(True, alpha=0.3)
                ax_plot.tick_params(colors=textColor)
                code_output = f"""import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('{fname}')
plt.figure(figsize=(10, 6))
plt.plot(df['{x_col}'], df['{y_col}'], color='{color_input}', marker='o', linewidth=2)
plt.xlabel('{x_col}')
plt.ylabel('{y_col}')
plt.title('Line Chart: {y_col} vs {x_col}')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()"""
            elif selected_graph =="scatter":
                ax_plot.scatter(data_df[x_col], data_df[y_col], color=color_input, alpha=0.6)
                ax_plot.set_xlabel(x_col, color=textColor)
                ax_plot.set_ylabel(y_col, color=textColor)
                ax_plot.set_title(f'Scatter Plot: {y_col} vs {x_col}', color=textColor)
                ax_plot.grid(True, alpha=0.3)
                ax_plot.tick_params(colors=textColor)
                code_output = f"""import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('{fname}')
plt.figure(figsize=(10, 6))
plt.scatter(df['{x_col}'], df['{y_col}'], color='{color_input}', alpha=0.6)
plt.xlabel('{x_col}')
plt.ylabel('{y_col}')
plt.title('Scatter Plot: {y_col} vs {x_col}')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()"""
            elif selected_graph == "pie":
                counts = data_df[x_col].value_counts()
                colors_pie = plt.cm.Set3(range(len(counts)))
                ax_plot.pie(counts.values, labels=counts.index, autopct='%1.1f%%', colors=colors_pie)
                ax_plot.set_title(f'Pie Chart: {x_col} Distribution', color=textColor)
                code_output = f"""import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('{fname}')
vals = df['{x_col}'].value_counts()
plt.figure(figsize=(10, 6))
plt.pie(vals.values, labels=vals.index, autopct='%1.1f%%')
plt.title('Pie Chart: {x_col} Distribution')
plt.tight_layout()
plt.show()"""
            elif selected_graph == "histogram":
                ax_plot.hist(data_df[x_col], bins=10, color=color_input, alpha=0.7, edgecolor='black')
                ax_plot.set_xlabel(x_col, color=textColor)
                ax_plot.set_ylabel('Frequency', color=textColor)
                ax_plot.set_title(f'Histogram: {x_col} Distribution', color=textColor)
                ax_plot.grid(True, alpha=0.3)
                ax_plot.tick_params(colors=textColor)
                code_output = f"""import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('{fname}')
plt.figure(figsize=(10, 6))
plt.hist(df['{x_col}'], bins=10, color='{color_input}', alpha=0.7, edgecolor='black')
plt.xlabel('{x_col}')
plt.ylabel('Frequency')
plt.title('Histogram: {x_col} Distribution')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()"""
            elif selected_graph == "heatmap":
                numeric_cols = data_df.select_dtypes(include="number")
                if numeric_cols.shape[1] < 2:
                    raise ValueError("Need at least two numeric columns for heatmap.")
                cmap_used = color_input if color_input in plt.colormaps() else "coolwarm"
                sns.heatmap(numeric_cols.corr(), ax=ax_plot, cmap=cmap_used, annot=True, center=0)
                ax_plot.set_title('Correlation Heatmap', color=textColor)
                ax_plot.tick_params(colors=textColor)
                code_output = f"""import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('{fname}')
num_data = df.select_dtypes(include='number')
plt.figure(figsize=(10, 6))
sns.heatmap(num_data.corr(), cmap='{cmap_used}', annot=True, center=0)
plt.title('Correlation Heatmap')
plt.tight_layout()
plt.show() """
            plt.tight_layout()
            # show plot
            st.pyplot(fig)
            
            # show code
            st.header("Generated Python Code")
            st.code(code_output, language="python")
        except Exception as e:
            st.error(f"❌ Error generating plot: {e}")
else:
    st.info("📁 Please upload a CSV file to begin visualization.")
st.markdown("---")
st.markdown("### 💡 Tips")
st.markdown("""
- For best results, ensure your CSV has headers
- Use color names ('red', 'blue') or hex codes ('#ff0000')
- Heatmaps work best with numeric data
- Large datasets may take longer to process
""")