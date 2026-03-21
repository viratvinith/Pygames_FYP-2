import streamlit as st


def render_explanation():

    with st.expander("AI System Explanation", expanded=False):

        st.markdown("""
### Agents

Vehicle Agents
- Ambulance
- Police

Traffic Signal Agents
- North
- South
- East
- West

### State Parameters

Vehicle State
- Front distance
- Rear distance
- Lane density
- Speed
- Blocked time
- Adjacent lane availability

Signal State
- Queue length
- Average speed
- Emergency vehicle presence
- Current phase
- Timer

### Actions

Vehicle
- Keep Lane
- Change Lane
- Slow Down
- Accelerate

Signal
- Keep Phase
- Switch Phase
- Extend Phase

### Reward / Penalty

Vehicle Reward
- Fast progress
- Overtaking slow vehicles

Vehicle Penalty
- Blocking
- Excessive braking

Signal Reward
- Reduced queue
- Faster EV movement
        """)