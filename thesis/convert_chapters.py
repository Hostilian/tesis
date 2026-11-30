import os
import re
import textwrap

def markdown_to_latex(md_content):
    # Windows checkouts have CRLF endings; the patterns below expect \n.
    md_content = md_content.replace('\r\n', '\n')

    # Leading HTML comments (e.g. the AI-use marker) become LaTeX comments, so
    # the marker survives the conversion and the heading below is still found.
    lines = md_content.split('\n')
    head = []
    comment = re.compile(r'\s*<!--([\s\S]*?)-->\s*')
    while lines and comment.fullmatch(lines[0]):
        head.append('% ' + comment.fullmatch(lines[0]).group(1).strip())
        lines = lines[1:]

    # Strip the top level heading (e.g. # Chapter 1: Introduction)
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
        # Remove numbers from title like "1.1 Background" or appendix "D.1 Maps"
        # to let LaTeX handle numbering
        title = re.sub(r'^(?:[A-Z]\.)?[0-9\.]+\s+', '', title)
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
            
        # Parse headers and alignments
        headers = [c.strip() for c in table_lines[0].split('|')[1:-1]]
        alignments = [c.strip() for c in table_lines[1].split('|')[1:-1]]
        
        col_count = len(headers)
        rows = [[c.strip() for c in r.split('|')[1:-1]] for r in table_lines[2:]]
        rows = [r for r in rows if len(r) == col_count]
        # In a wide table, columns with long cells wrap (tabularx X column)
        # instead of running into the right margin.
        widths = [max([len(headers[i])] + [len(r[i]) for r in rows])
                  for i in range(col_count)]
        wrap = sum(widths) > 60
        col_spec = ""
        for i, a in enumerate(alignments):
            if a.startswith(':') and a.endswith(':'):
                col_spec += 'c'
            elif a.endswith(':'):
                col_spec += 'r'
            elif wrap and widths[i] > 20:
                col_spec += r'>{\raggedright\arraybackslash}X'
            else:
                col_spec += 'l'
        env = 'tabularx' if 'X' in col_spec else 'tabular'
        width_arg = r'{\linewidth}' if env == 'tabularx' else ''

        latex_table = []
        latex_table.append(f"\\begin{{table}}[h]")
        latex_table.append(f"\\centering")
        latex_table.append(f"\\begin{{{env}}}{width_arg}{{{col_spec}}}")
        latex_table.append(f"\\toprule")
        latex_table.append(" & ".join(headers) + " \\\\")
        latex_table.append(f"\\midrule")
        
        for row_line in table_lines[2:]:
            cols = [c.strip() for c in row_line.split('|')[1:-1]]
            if len(cols) == col_count:
                latex_table.append(" & ".join(cols) + " \\\\")
                
        latex_table.append(f"\\bottomrule")
        latex_table.append(f"\\end{{{env}}}")
        latex_table.append(f"\\end{{table}}")
        return "\n".join(latex_table)
        
    md_content = table_pattern.sub(convert_table, md_content)
    
    # Replace markdown link syntax [text](url) with \href{url}{text}
    md_content = re.sub(r'\[(.*?)\]\((.*?)\)', r'\\href{\2}{\1}', md_content)

    # Before code blocks and math go back in, so verbatim text is untouched.
    md_content = breakable_code(md_content)

    for i, span in enumerate(math_spans):
        md_content = md_content.replace(f"@@MATHSPAN{i}@@", span)

    for i, code in enumerate(code_blocks):
        block = "{\\footnotesize\n\\begin{verbatim}\n" + code + "\n\\end{verbatim}\n}"
        md_content = md_content.replace(f"@@CODEBLOCK{i}@@", block)

    if head:
        md_content = '\n'.join(head) + '\n' + md_content
    return md_content


# Characters that are safe inside \url{} and \path{} in any argument
# (braces only when balanced, checked below).
SAFE_CODE = re.compile(r'[A-Za-z0-9._/:<>?=+~{}\[\]\-]+')
HEADING_LINE = re.compile(r'\s*\\(chapter|section|subsection|subsubsection|caption)\b')


def breakable_code(tex):
    r"""Let long paths, URLs and ids in \texttt{} break across lines.

    \texttt{} never breaks inside a word, so a long file path or product id
    runs into the margin. \url{} and \path{} (with the xurl package) may break
    after any character. Short code, code with characters that would need
    escaping, and anything in a heading or caption stay as \texttt{}.
    """
    def repl(match):
        plain = match.group(1).replace('\\allowbreak{}', '')
        plain = plain.replace('\\_', '_').replace('\\{', '{').replace('\\}', '}')
        if len(plain) < 14 or not SAFE_CODE.fullmatch(plain) or not re.search(r'[/_.]', plain):
            return match.group(0)
        if plain.count('{') != plain.count('}'):
            return match.group(0)
        macro = '\\url' if re.match(r'https?://', plain) else '\\path'
        return macro + '{' + plain + '}'

    # \texttt{...} whose content is plain text, \_, \{, \} or \allowbreak{}.
    texttt = re.compile(r'\\texttt\{((?:\\allowbreak\{\}|\\[_{}]|[^{}\\])*)\}')
    lines = tex.split('\n')
    for i, line in enumerate(lines):
        if not HEADING_LINE.match(line):
            lines[i] = texttt.sub(repl, line)
    return '\n'.join(lines)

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
