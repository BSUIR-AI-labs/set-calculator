import streamlit as st
import core.validator_manager as vm
from consts import DEFAULT_UNIVERSAL_SET
import core.operations_parser as op

if "sets" not in st.session_state:
    st.session_state.sets = {"U": DEFAULT_UNIVERSAL_SET}
    st.session_state.expression = ''
    st.session_state.result = None
    st.session_state.u_is_users = False
    st.session_state.temp_set = {}


def add_symbol(symbol):
    st.session_state.expression += symbol
    st.session_state.result = None


def add_backspace():
    if len(st.session_state.expression) <= 0: return
    st.session_state.expression = st.session_state.expression[:len(st.session_state.expression) - 1]
    st.session_state.result = None


def format_set_latex(elements: tuple, set_type: str) -> str:
    if elements is None:
        return ""
    if len(elements) == 0:
        return r"\varnothing"
    result =  ", ".join(map(str, elements))
    if set_type == "correspondence": result = "(" + result + ")"
    else: result = r"\{" + result + r"\}"
    result = result.replace("'", "")
    result = result.replace("[", r"\{").replace("]", r"\}")
    return result.replace(r"\{\}", r"\varnothing")

def create_operation():
    st.session_state.result = None
    if len(st.session_state.expression) == 0:
        st.error("Expression is null.")
        return
    if not vm.operations_is_valid(st.session_state.expression):
        st.error("Expression is not valid. Check brackets and operators.")
        return
    if not st.session_state.sets:
        st.error("You have not got any sets.")
        return

    expression = st.session_state.expression.replace(" ", "")
    set_map = dict(st.session_state.sets)
    try:
        status, expression = op.processing_images_and_preimages(expression, set_map)
        if not status:
            st.error("Error in image or preimage calculation.")
            return
        result_in_letter = op.get_operation(expression, set_map)
        if not result_in_letter or result_in_letter not in set_map:
            st.error("Operation failed. Check types of sets.")
            return
        st.session_state.result = set_map[result_in_letter]
    except Exception as e:
        st.session_state.result = None
        st.error(f"Error: {e}")



st.header("Your sets")
tab1, tab2, tab3 = st.tabs(["Unordered set", "Graphics", "Correspondence"])
with tab1.form("unordered_set_form", clear_on_submit=True):
    col1, col2 = st.columns([1, 5])
    name = col1.text_input("Set name", max_chars=1).strip()
    naming_warning = col1.caption("You can write only A-Z letters. If you write U, universal set will be changed.")
    elements = col2.text_input("Set elements", placeholder="for ex: 1,2,3")
    elements_warning = col2.caption("You can write only A-Z, a-z and numbers for 1000.")
    ok = st.form_submit_button("Add")
    if ok:
        is_successfull, error_message, input_set = vm.validate_unordered_set_input(name, elements)
        if not is_successfull:
            st.error(f"There is some problems with your input: {error_message}")
        else:
            st.session_state.sets[name] = [input_set, "unordered"]
            if name == 'U': st.session_state.u_is_users = True

with tab2.form("graphics_form", clear_on_submit=True):
    
    col1, col2, col3 = st.columns(3)
    name = col1.text_input("Graphics name", max_chars=1)
    naming_warning = col1.caption("You can write only A-Z letters. If you write U, universal set will be changed.")
    first_element = col2.text_input("First element", max_chars=1)
    second_element = col3.text_input("Second element", max_chars=1)
    warning1 = col2.caption("You can write only A-Z, a-z and numbers for 1000.")
    warning2 = col2.caption("You can write only A-Z, a-z and numbers for 1000.")
    pair_ok = col2.form_submit_button("Add pair")
    set_ok = col1.form_submit_button("Add set")

    if pair_ok:
        if len(name) == 0: 
            st.error("You can't add element without naming of set.")
        else:
            if name in st.session_state.temp_set:
                if not ((first_element, second_element) in st.session_state.temp_set[name][0]): 
                    st.session_state.temp_set[name][0].append((first_element, second_element))
            else:
                st.session_state.temp_set[name] = [0, 0]
                st.session_state.temp_set[name][0] = [(first_element, second_element)]
                st.session_state.temp_set[name][1] = "graphics"
    if set_ok:
        if len(name) == 0:
            st.error("You can't add set without it's naming.")
        elif name not in st.session_state.temp_set:
            st.session_state.temp_set[name] = [[], "graphics"]
        if first_element and second_element:
            st.session_state.temp_set[name][0].append((first_element, second_element))
        st.session_state.sets[name] = tuple(st.session_state.temp_set[name])
        del st.session_state.temp_set[name]

with tab3.form("correspondencs_form", clear_on_submit=True):

    
    col1, col2, col3, col4 = st.columns(4)
    name = col1.text_input("Correspondence name", max_chars=1)
    naming_warning = col1.caption("You can write only A-Z letters. If you write U, universal set will be changed.")
    x_elements = col2.text_input("Domain set", placeholder="for ex: 1,2,3")
    y_elements = col3.text_input("Target set", placeholder="for ex: 1,2,3")
    g_first = col4.text_input("First element pair", max_chars=1)
    g_second = col4.text_input("Second element pair", max_chars=1)
    pair_ok = col4.form_submit_button("Add pair")
    x_ok = col2.form_submit_button("Add domain set")
    y_ok = col3.form_submit_button("Add target set")
    set_ok = col1.form_submit_button("Add set")
        
    if x_ok or y_ok:
        elements = x_elements
        if y_ok: elements = y_elements
        is_successfull, error_message, input_set = vm.validate_unordered_set_input(name, elements)
        if not is_successfull:
            st.error(f"There is some problems with your input: {error_message}")
        else:
            if name not in st.session_state.temp_set:
                st.session_state.temp_set[name] = [[[], [], []], "correspondence"]
            if x_ok:
                st.session_state.temp_set[name][0][0] = input_set
            else:
                st.session_state.temp_set[name][0][1] = input_set
        print(st.session_state.temp_set[name])
    if pair_ok:
        if name not in st.session_state.temp_set:
            st.error("You cannot enter graphics before entering domain and target set.")
        else:
            domain = st.session_state.temp_set[name][0][0]
            target = st.session_state.temp_set[name][0][1]
            if g_first not in domain or g_second not in target:
                st.error("Graphics value is not belong to decart's multiple of domain and target.")
            elif (g_first, g_second) not in st.session_state.temp_set[name][0][2]:
                st.session_state.temp_set[name][0][2].append((g_first, g_second))

    if set_ok:
        st.session_state.temp_set[name][0] = tuple(st.session_state.temp_set[name][0])
        st.session_state.sets[name] = tuple(st.session_state.temp_set[name])
        del st.session_state.temp_set[name]
        print(st.session_state.sets[name])



if st.session_state.temp_set:
            tab3.subheader("Your temp correspondences:")
            for name, elements in st.session_state.temp_set.items():
                set_type = elements[1]
                if set_type != "correspondence": continue
                tab3.latex(rf"{name} = {format_set_latex(elements[0], elements[1])}")


if st.session_state.temp_set:
            tab2.subheader("Your temp graphics:")
            for name, elements in st.session_state.temp_set.items():
                set_type = elements[1]
                if set_type != "graphics": continue
                tab2.latex(rf"{name} = {format_set_latex(elements[0], elements[1])}")


if st.session_state.sets:
    st.subheader("Your sets:")
    for name, elements in st.session_state.sets.items():
        if name == 'U' and st.session_state.u_is_users == False: continue
        st.latex(rf"{name} = {format_set_latex(elements[0], elements[1])}")
    if st.button("Clear all sets"):
        st.session_state.sets = {'U': DEFAULT_UNIVERSAL_SET}
        st.session_state.result = None
        st.session_state.u_is_users = False
        st.rerun()


st.header("Your expression")
con = st.container()
if st.session_state.expression:
    con.latex(vm.validate_expression_output(st.session_state.expression, to_latex=True))
if st.session_state.sets:
    cols = con.columns(len(st.session_state.sets), gap="small")
    i = 0
    for name in st.session_state.sets:
        cols[i].button(name, f"{name}_button", on_click=add_symbol, args=(name,), use_container_width=True)
        i += 1

    
cols_operands = con.columns(5, gap="small")
intersection_btn = cols_operands[0].button("∩", "intersection_button", on_click=add_symbol, args=('-',), use_container_width=True)
union_btn = cols_operands[1].button("∪", "union_button", on_click=add_symbol, args=('+',), use_container_width=True)
complement_btn = cols_operands[2].button("c", "complement_button", on_click=add_symbol, args=("'",), use_container_width=True)
diff_btn = cols_operands[3].button("/", "diff_button", on_click=add_symbol, args=('/',), use_container_width=True)
sym_dif_btn = cols_operands[4].button("△", "sym_diff_button", on_click=add_symbol, args=('%',), use_container_width=True)

cols_graphics_operands = con.columns(4, gap="small")
inversion_btn = cols_graphics_operands[0].button("⁻¹", "inversion_button", on_click=add_symbol, args=("~",), use_container_width=True)
composition_btn = cols_graphics_operands[1].button("∘", "composition_button", on_click=add_symbol, args=("0",), use_container_width=True)
first_projection_btn = cols_graphics_operands[2].button("pr₁", "first_projection_button", on_click=add_symbol, args=("1",), use_container_width=True)
second_projection_btn = cols_graphics_operands[3].button("pr₂", "second_projection_button", on_click=add_symbol, args=("2",), use_container_width=True)


cols_correspondences_operands = con.columns(1, gap="small")
decart_multiple_btn = cols_correspondences_operands[0].button("×", "decart_button", on_click=add_symbol, args=("#",), use_container_width=True)


cols_other_btns = con.columns(3, gap="small")
opened_br_btn = cols_other_btns[0].button("(", "opened_bracket_button", on_click=add_symbol, args=("(",), use_container_width=True)
closed_br_btn = cols_other_btns[1].button(")", "closed_bracket_button", on_click=add_symbol, args=(")",), use_container_width=True)
backspace_btn = cols_other_btns[2].button("Backspace", "backspace_button", on_click=add_backspace, use_container_width=True)
operations_cols = con.columns(2)
create_operation_btn = operations_cols[0].button("Create operation", "create_operation_button", on_click=create_operation, use_container_width=True)
if operations_cols[1].button("Clear all operations", use_container_width=True):
    st.session_state.expression = ''
    st.session_state.result = None


st.header("Your result")
if st.session_state.result is not None and len(st.session_state.result) == 2:
    st.latex(rf"\text{{Result}} = {format_set_latex(*st.session_state.result)}")
else:
    st.latex("")