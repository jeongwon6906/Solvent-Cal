import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 페이지 설정
st.set_page_config(page_title="LC Solvent Calculator", layout="wide")

st.title("🧪 LC Gradient Solvent Calculator")
st.markdown("표에 **Time**, **Flow**, **% B**를 입력하면 자동으로 소모량을 계산합니다.")

# ---------------------------------------------------------
# 1. 사용자 입력 (엑셀처럼 편집 가능한 표)
# ---------------------------------------------------------
st.subheader("1. Gradient Table 입력")

# 초기 데이터 구조
default_data = pd.DataFrame(
    [
        {"Time (min)": 0.0, "Flow (mL/min)": 0.3, "% B": 3.0},
        {"Time (min)": 15.6, "Flow (mL/min)": 0.3, "% B": 16.0},
        {"Time (min)": 36.0, "Flow (mL/min)": 0.3, "% B": 60.0},
        {"Time (min)": 36.5, "Flow (mL/min)": 0.3, "% B": 100.0},
        {"Time (min)": 38.0, "Flow (mL/min)": 0.3, "% B": 100.0},
        {"Time (min)": 38.5, "Flow (mL/min)": 0.3, "% B": 3.0},
        {"Time (min)": 44.0, "Flow (mL/min)": 0.3, "% B": 3.0},
    ]
)

# 데이터 에디터 (사용자가 행을 추가/삭제/수정 가능)
input_df = st.data_editor(default_data, num_rows="dynamic", use_container_width=True)

# ---------------------------------------------------------
# 2. 계산 로직 (버튼 누를 필요 없이 실시간 계산)
# ---------------------------------------------------------
if not input_df.empty:
    df = input_df.copy()
    
    # % A 자동 계산
    df['% A'] = 100 - df['% B']

    # 구간별 소모량 계산 (사다리꼴 공식)
    vol_a_list = [0.0]
    vol_b_list = [0.0]

    # 데이터프레임 인덱스 리셋 (계산 안전성 확보)
    df = df.sort_values(by="Time (min)").reset_index(drop=True)

    for i in range(1, len(df)):
        dt = df.loc[i, 'Time (min)'] - df.loc[i-1, 'Time (min)']
        flow = df.loc[i, 'Flow (mL/min)']
        
        avg_b = (df.loc[i, '% B'] + df.loc[i-1, '% B']) / 2
        avg_a = (df.loc[i, '% A'] + df.loc[i-1, '% A']) / 2
        
        step_vol_b = dt * flow * (avg_b / 100)
        step_vol_a = dt * flow * (avg_a / 100)
        
        vol_b_list.append(step_vol_b)
        vol_a_list.append(step_vol_a)

    df['Step Vol A (mL)'] = vol_a_list
    df['Step Vol B (mL)'] = vol_b_list

    total_a = df['Step Vol A (mL)'].sum()
    total_b = df['Step Vol B (mL)'].sum()
    total_vol = total_a + total_b

    # ---------------------------------------------------------
    # 3. 결과 화면 출력
    # ---------------------------------------------------------
    st.divider()
    
    # 상단 요약 지표 (Metrics)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("총 분석 시간", f"{df['Time (min)'].max()} min")
    c2.metric("Total Solvent A", f"{total_a:.2f} mL")
    c3.metric("Total Solvent B", f"{total_b:.2f} mL")
    c4.metric("Total Volume", f"{total_vol:.2f} mL")

    st.divider()

    col_graph, col_table = st.columns([1.5, 1])

    with col_graph:
        st.subheader("2. Gradient Profile & Area")
        fig, ax = plt.subplots(figsize=(8, 5))
        
        # Plot B
        ax.plot(df['Time (min)'], df['% B'], label='% B', color='navy', marker='o')
        ax.fill_between(df['Time (min)'], 0, df['% B'], color='skyblue', alpha=0.4)
        
        # Plot A (Optional visual)
        # ax.plot(df['Time (min)'], df['% A'], label='% A', color='firebrick', linestyle='--')
        
        ax.set_xlabel('Time (min)')
        ax.set_ylabel('% B Composition')
        ax.set_ylim(0, 105)
        ax.set_title(f"Solvent Usage Area (Total: {total_vol:.2f} mL)")
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.legend()
        
        st.pyplot(fig)

    with col_table:
        st.subheader("3. 상세 계산 데이터")
        st.dataframe(df[['Time (min)', '% A', '% B', 'Step Vol A (mL)', 'Step Vol B (mL)']].style.format("{:.2f}"), use_container_width=True)

else:
    st.warning("데이터를 입력해주세요.")