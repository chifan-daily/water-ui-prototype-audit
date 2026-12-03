"""Color the 差异： line in 问题描述 without replacing other XLSX parts."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import copy
import re
import sys
import xml.etree.ElementTree as ET

N = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ET.register_namespace('', N)
ET.register_namespace('r', R)

def apply(filename):
    file = Path(filename)
    with ZipFile(file) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    shared = []
    if 'xl/sharedStrings.xml' in parts:
        shared = list(ET.fromstring(parts['xl/sharedStrings.xml']))
    def content(cell):
        if cell.get('t') == 's':
            return shared[int(cell.find('{'+N+'}v').text)]
        if cell.get('t') == 'str':
            node = ET.Element('{'+N+'}is')
            value = cell.find('{'+N+'}v')
            ET.SubElement(node, '{'+N+'}t').text = value.text if value is not None else ''
            return node
        return cell.find('{'+N+'}is')
    def plain(node):
        return ''.join(t.text or '' for t in node.iter('{'+N+'}t')) if node is not None else ''
    changed = 0
    for name, data in list(parts.items()):
        if not re.fullmatch(r'xl/worksheets/sheet\d+\.xml', name):
            continue
        root = ET.fromstring(data)
        cells = list(root.iter('{'+N+'}c'))
        columns = {re.sub(r'\d+', '', c.get('r')) for c in cells if plain(content(c)) == '问题描述'}
        touched = False
        for cell in cells:
            if re.sub(r'\d+', '', cell.get('r')) not in columns:
                continue
            old = content(cell)
            value = plain(old)
            intervals = [m.span() for m in re.finditer(r'(?m)^差异[：:][^\n]*', value)]
            if not intervals:
                continue
            result = ET.Element('{'+N+'}is')
            runs = list(old.findall('{'+N+'}r'))
            if not runs:
                run = ET.Element('{'+N+'}r')
                ET.SubElement(run, '{'+N+'}t').text = value
                runs = [run]
            offset = 0
            for source_run in runs:
                text = plain(source_run)
                stops = {0, len(text)}
                for start, end in intervals:
                    if offset < start < offset+len(text): stops.add(start-offset)
                    if offset < end < offset+len(text): stops.add(end-offset)
                stops = sorted(stops)
                for start, end in zip(stops, stops[1:]):
                    run = ET.SubElement(result, '{'+N+'}r')
                    props = source_run.find('{'+N+'}rPr')
                    props = copy.deepcopy(props) if props is not None else ET.Element('{'+N+'}rPr')
                    if any(a <= offset+start < b for a,b in intervals):
                        for c in list(props.findall('{'+N+'}color')): props.remove(c)
                        ET.SubElement(props, '{'+N+'}color', {'rgb':'FFC00000'})
                    if len(props): run.append(props)
                    ET.SubElement(run, '{'+N+'}t', {'{http://www.w3.org/XML/1998/namespace}space':'preserve'}).text = text[start:end]
                offset += len(text)
            assert plain(result) == value
            for child in list(cell):
                if child.tag in {'{'+N+'}v', '{'+N+'}is'}: cell.remove(child)
            cell.set('t', 'inlineStr')
            cell.append(result)
            changed += 1
            touched = True
        if touched:
            parts[name] = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    if not changed:
        raise ValueError('No 差异： lines found under 问题描述 headers')
    temp = file.with_suffix('.red.tmp')
    with ZipFile(temp, 'w', ZIP_DEFLATED) as z:
        for name, data in parts.items(): z.writestr(name, data)
    temp.replace(file)
    print(f'Colored {changed} difference lines red; text preserved')

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: mark_difference_red.py report.xlsx')
    apply(sys.argv[1])
