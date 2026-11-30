import os
import re
import textwrap

def markdown_to_latex(md_content):
    # Windows checkouts have CRLF endings; the patterns below expect \n.
    md_content = md_content.replace('\r\n', '\n')

    # Strip the top level heading (e.g. # Chapter 1: Introduction)
    lines = md_content.split('\n')
    if lines and lines[0].startswith('# '):
        lines = lines[1:]
    md_content = '\n'.join(lines)

    # Fenced code blocks (```lang ... ```) must reach LaTeX untouched, so take
    # them out before any other rule runs and put them back as verbatim at the
    # end. Without this, the inline-code rule turns ``` into \texttt{}` and the
    # escaping rules mangle the code (LaTeX then stops at the first '#').
    code_blocks = []

    def stash_code(match):
        code_blocks.append(textwrap.dedent(match.group(2)))
        return f"{match.group(1)}@@CODEBLOCK{len(code_blocks) - 1}@@"

    # Fences may be indented (code inside a list item).
    md_content = re.sub(r'^([ \t]*)```[^\n]*\n(.*?)\n[ \t]*```[ \t]*$', stash_code,
                        md_content, flags=re.MULTILINE | re.DOTALL)

    # Math ($...$ and $$...$$) is already LaTeX: shield it from the escaping
    # rules below, which would otherwise turn subscripts Z_t into Z\_t.
    # An escaped \$ (currency) is not math.
    math_spans = []

    def stash_math(match):
        math_spans.append(match.group(0))
        return f"@@MATHSPAN{len(math_spans) - 1}@@"

    md_content = re.sub(r'(?<!\\)\$\$.+?(?<!\\)\$\$|(?<!\\)\$[^$\n]+?(?<!\\)\$', stash_math,
                        md_content, flags=re.DOTALL)

    # URLs written as inline code become \url{} (xurl lets them break across
    # lines; \texttt cannot). Stashed like math so the escaping below skips them.
    def stash_url(match):
        math_spans.append("\\url{" + match.group(1) + "}")
        return f"@@MATHSPAN{len(math_spans) - 1}@@"

    md_content = re.sub(r'`(https?://[^`\s]+)`', stash_url, md_content)

    # A markdown horizontal rule on its own line would print as an em dash.
    md_content = re.sub(r'^---[ \t]*$', r'\\medskip', md_content, flags=re.MULTILINE)

    # Strip Section 2.10 if present (Bibliography list, since LaTeX handles this automatically)
    if "## 2.10" in md_content:
        md_content = md_content.split("## 2.10")[0]
    
    # Replace markdown bold **text** with \textbf{text}
    md_content = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', md_content)
    
    # Replace markdown italic *text* with \textit{text}
    # Be careful not to match list items
    md_content = re.sub(r'(?<!\S)\*(?!\s)(.*?)\*', r'\\textit{\1}', md_content)
    
    # Replace inline code `code` with \texttt{code}
    md_content = re.sub(r'`(.*?)`', r'\\texttt{\1}', md_content)
    
    # Convert citation markers [R2xx] or [R2xx, R2yy] to \cite{R2xx, R2yy}
    md_content = re.sub(r'\[(R2\d+(?:\s*,\s*R2\d+)*)\]', lambda m: '\\cite{' + ', '.join(p.strip() for p in m.group(1).split(',')) + '}', md_content)
    
    # Replace headers
    # ## Section -> \section{Section}
    # ### Subsection -> \subsection{Subsection}
    # #### Subsubsection -> \subsubsection{Subsubsection}
    def replace_headers(match):
        level = len(match.group(1))
        title = match.group(2).strip()
        # Remove numbers from title like "1.1 Background" to let LaTeX handle numbering
        title = re.sub(r'^[0-9\.]+\s+', '', title)
        if level == 2:
            return f"\\section{{{title}}}"
        elif level == 3:
            return f"\\subsection{{{title}}}"
        else:
            return f"\\subsubsection{{{title}}}"
            
    md_content = re.sub(r'^(#{2,4})\s+(.*)$', replace_headers, md_content, flags=re.MULTILINE)
    
    # Escape special characters like %, _, & that are not part of LaTeX commands
    # For now, let's escape %, _, & safely
    md_content = re.sub(r'(?<!\\)%', r'\\%', md_content)
    md_content = re.sub(r'(?<!\\)_', r'\\_', md_content)
    md_content = re.sub(r'(?<!\\)&', r'\\&', md_content)
    
    # Lists
    # Bullet lists: lines starting with - or * or +
    lines = md_content.split('\n')
    in_list = False
    list_type = None # 'itemize' or 'enumerate'
    new_lines = []
    
    for line in lines:
        bullet_match = re.match(r'^\s*[\-\*\+]\s+(.*)$', line)
        enum_match = re.match(r'^\s*\d+\.\s+(.*)$', line)
        
        if bullet_match:
            if not in_list or list_type != 'itemize':
                if in_list:
                    new_lines.append(f"\\end{{{list_type}}}")
                new_lines.append("\\begin{itemize}")
                in_list = True
                list_type = 'itemize'
            item_text = bullet_match.group(1)
            new_lines.append(f"  \\item {item_text}")
        elif enum_match:
            if not in_list or list_type != 'enumerate':
                if in_list:
                    new_lines.append(f"\\end{{{list_type}}}")
                new_lines.append("\\begin{enumerate}")
                in_list = True
                list_type = 'enumerate'
            item_text = enum_match.group(1)
            new_lines.append(f"  \\item {item_text}")
        else:
            if in_list and (line.startswith('  ') or line.startswith('\t') or line.strip() == ''):
                new_lines.append(line)
            else:
                if in_list:
                    new_lines.append(f"\\end{{{list_type}}}")
                    in_list = False
                    list_type = None
                new_lines.append(line)
            
    if in_list:
        new_lines.append(f"\\end{{{list_type}}}")
        
    md_content = '\n'.join(new_lines)
    
    # Convert markdown tables to LaTeX tabular
    table_pattern = re.compile(r'((?:^\|.*\|$\n?)+)', re.MULTILINE)
    
    def convert_table(match):
        table_lines = match.group(1).strip().split('\n')
        if len(table_lines) < 2:
            return match.group(1)
            
        # Parse headers (row 2 is the markdown alignment row; with wrapping
        # columns its l/c/r alignment no longer applies)
        headers = [c.strip() for c in table_lines[0].split('|')[1:-1]]
        col_count = len(headers)

        latex_table = []
        latex_table.append("\\begin{table}[h]")
        latex_table.append("\\centering")
        latex_table.append("\\small")
        # Wrapping columns: text in l/c/r columns runs off the page.
        wrap_col = ">{\\raggedright\\arraybackslash}X"
        latex_table.append("\\begin{tabularx}{\\textwidth}{" + wrap_col * col_count + "}")
        latex_table.append("\\toprule")
        latex_table.append(" & ".join(headers) + " \\\\")
        latex_table.append("\\midrule")
        
        for row_line in table_lines[2:]:
            cols = [c.strip() for c in row_line.split('|')[1:-1]]
            if len(cols) == col_count:
                latex_table.append(" & ".join(cols) + " \\\\")
                
        latex_table.append("\\bottomrule")
        latex_table.append("\\end{tabularx}")
        latex_table.append("\\end{table}")
        return "\n".join(latex_table)
        
    md_content = table_pattern.sub(convert_table, md_content)
    
    # Replace markdown link syntax [text](url) with \href{url}{text}
    md_content = re.sub(r'\[(.*?)\]\((.*?)\)', r'\\href{\2}{\1}', md_content)

    for i, span in enumerate(math_spans):
        md_content = md_content.replace(f"@@MATHSPAN{i}@@", span)

    for i, code in enumerate(code_blocks):
        # fvextra's Verbatim wraps long lines instead of running off the page.
        block = (
            "\\begin{Verbatim}[fontsize=\\footnotesize,breaklines,breakanywhere]\n"
            + code
            + "\n\\end{Verbatim}"
        )
        md_content = md_content.replace(f"@@CODEBLOCK{i}@@", block)

    return md_content

def main():
    src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "chapters"))
    dest_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "latex", "chapters"))
    
    os.makedirs(dest_dir, exist_ok=True)
    
    print(f"Converting markdown files from {src_dir} to LaTeX in {dest_dir}...")
    
    files = [f for f in os.listdir(src_dir) if f.endswith('.md')]
    for file in files:
        src_path = os.path.join(src_dir, file)
        dest_file = file[:-3] + ".tex"
        dest_path = os.path.join(dest_dir, dest_file)
        
        print(f"Converting {file} -> {dest_file}...")
        with open(src_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        latex_content = markdown_to_latex(content)
        
        with open(dest_path, "w", encoding="utf-8") as f:
            f.write(latex_content)
            
    print("Conversion complete!")

if __name__ == "__main__":
    main()
