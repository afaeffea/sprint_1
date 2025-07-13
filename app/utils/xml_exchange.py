import xml.etree.ElementTree as ET
from datetime import datetime

def export_tools_to_xml(tools: list[dict]) -> bytes:
    root = ET.Element("Инструменты")

    for tool in tools:
        tool_el = ET.SubElement(root, "Инструмент")

        ET.SubElement(tool_el, "Идентификатор").text = str(tool["id"])
        ET.SubElement(tool_el, "Наименование").text = tool["name"]
        ET.SubElement(tool_el, "QRКод").text = tool["qr_code"]
        ET.SubElement(tool_el, "Местоположение").text = tool["location"]
        ET.SubElement(tool_el, "Статус").text = tool["status"]

    tree = ET.ElementTree(root)
    from io import BytesIO
    xml_output = BytesIO()
    tree.write(xml_output, encoding="utf-8", xml_declaration=True)
    return xml_output.getvalue()
