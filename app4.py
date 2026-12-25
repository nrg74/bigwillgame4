import base64
import hashlib
import json
import random
import tempfile
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Block Blast", page_icon="🧱", layout="wide")

_COMPONENT_HTML = base64.b64decode(
    (
        b"PCFkb2N0eXBlIGh0bWw+CjxodG1sPgo8aGVhZD4KPG1ldGEgY2hhcnNldD0idXRmLTgiPgo8c3R5bGU+Cjpyb290IHsgY29sb3Itc2NoZW1lOiBkYXJrOyB9"
        b"CiogeyBib3gtc2l6aW5nOiBib3JkZXItYm94OyB9Cmh0bWwsIGJvZHkgewogIG1hcmdpbjogMDsgcGFkZGluZzogMDsgYmFja2dyb3VuZDogdHJhbnNwYXJl"
        b"bnQ7CiAgY29sb3I6ICNmMWY1Zjk7IGZvbnQtZmFtaWx5OiBJbnRlciwgIlNlZ29lIFVJIiwgQXJpYWwsIHNhbnMtc2VyaWY7CiAgLXdlYmtpdC10YXAtaGln"
        b"aGxpZ2h0LWNvbG9yOiB0cmFuc3BhcmVudDsKfQoubGF5b3V0IHsgd2lkdGg6IDEwMCU7IG1heC13aWR0aDogNzIwcHg7IG1hcmdpbjogMCBhdXRvOyBwYWRk"
        b"aW5nOiA1cHggNHB4IDEycHg7IH0KaDIgeyBtYXJnaW46IDEwcHggMCA4cHg7IGZvbnQtc2l6ZTogMXJlbTsgbGV0dGVyLXNwYWNpbmc6IC4wM2VtOyB9Ci5w"
        b"aWVjZXMgeyBkaXNwbGF5OmdyaWQ7IGdyaWQtdGVtcGxhdGUtY29sdW1uczpyZXBlYXQoMyxtaW5tYXgoMCwxZnIpKTsKICBnYXA6MTJweDsgbWFyZ2luOjhw"
        b"eCBhdXRvIDE0cHg7IH0KLnBpZWNlLWNhcmQgewogIG1pbi1oZWlnaHQ6MTEycHg7IGRpc3BsYXk6ZmxleDsgZmxleC1kaXJlY3Rpb246Y29sdW1uOyBhbGln"
        b"bi1pdGVtczpjZW50ZXI7CiAganVzdGlmeS1jb250ZW50OmNlbnRlcjsgZ2FwOjlweDsgcGFkZGluZzo5cHg7IGJvcmRlci1yYWRpdXM6MTZweDsKICBib3Jk"
        b"ZXI6MXB4IHNvbGlkICMyYjNjNTg7IGJhY2tncm91bmQ6bGluZWFyLWdyYWRpZW50KDE0NWRlZywjMTMxZjM0LCMwZTE3MjgpOwogIGNvbG9yOiNlMmU4ZjA7"
        b"IGN1cnNvcjpncmFiOyB1c2VyLXNlbGVjdDpub25lOyB0b3VjaC1hY3Rpb246bm9uZTsKICAtd2Via2l0LXVzZXItc2VsZWN0Om5vbmU7IC13ZWJraXQtdG91"
        b"Y2gtY2FsbG91dDpub25lOwogIGJveC1zaGFkb3c6MCA4cHggMjJweCAjMDIwNjE3NTU7IHRyYW5zaXRpb246dHJhbnNmb3JtIC4xMnMsYm9yZGVyLWNvbG9y"
        b"IC4xMnM7Cn0KLnBpZWNlLWNhcmQ6aG92ZXIgeyBib3JkZXItY29sb3I6IzM4YmRmODsgdHJhbnNmb3JtOnRyYW5zbGF0ZVkoLTJweCk7IH0KLnBpZWNlLWNh"
        b"cmQ6YWN0aXZlIHsgY3Vyc29yOmdyYWJiaW5nOyB0cmFuc2Zvcm06c2NhbGUoLjk3KTsgfQoucGllY2UtY2FyZC5zZWxlY3RlZCB7IGJvcmRlcjoycHggc29s"
        b"aWQgIzM4YmRmODsgYm94LXNoYWRvdzowIDAgMThweCAjMGVhNWU5NTU7IH0KLnBpZWNlLWNhcmQudXNlZCB7IG9wYWNpdHk6LjM4OyBjdXJzb3I6ZGVmYXVs"
        b"dDsgfQoucGllY2UtbmFtZSB7IGZvbnQtc2l6ZTouN3JlbTsgbGV0dGVyLXNwYWNpbmc6LjEzZW07IGNvbG9yOiM5NGEzYjg7IGZvbnQtd2VpZ2h0OjgwMDsg"
        b"fQoucGllY2Utc2hhcGUgeyBkaXNwbGF5OmdyaWQ7IGdhcDozcHg7IH0KLm1pbmktYmxvY2sgeyB3aWR0aDoyMHB4OyBoZWlnaHQ6MjBweDsgYm9yZGVyLXJh"
        b"ZGl1czo1cHg7CiAgYm94LXNoYWRvdzppbnNldCAwIDJweCAwICNmZmZmZmY2NiwwIDJweCA0cHggIzAwMDU7IH0KLm1pbmktZW1wdHkgeyB3aWR0aDoyMHB4"
        b"OyBoZWlnaHQ6MjBweDsgfQouaGVscCB7IHRleHQtYWxpZ246Y2VudGVyOyBjb2xvcjojOTRhM2I4OyBmb250LXNpemU6LjgycmVtOyBtYXJnaW46M3B4IDAg"
        b"MTRweDsgfQouYm9hcmQtc2hlbGwgewogIHdpZHRoOm1pbigxMDAlLDU5MHB4KTsgbWFyZ2luOjAgYXV0bzsgcGFkZGluZzo5cHg7IGJvcmRlci1yYWRpdXM6"
        b"MjFweDsKICBib3JkZXI6MXB4IHNvbGlkICMyYzNjNTg7IGJhY2tncm91bmQ6bGluZWFyLWdyYWRpZW50KDE0NWRlZywjMTIxYzMwLCMwZDE3MjkpOwogIGJv"
        b"eC1zaGFkb3c6MCAxOHB4IDUwcHggIzAyMDYxNzg4Owp9Ci5ib2FyZCB7IGRpc3BsYXk6Z3JpZDsgZ3JpZC10ZW1wbGF0ZS1jb2x1bW5zOnJlcGVhdCg4LG1p"
        b"bm1heCgwLDFmcikpOyBnYXA6NXB4OyB9Ci5jZWxsIHsKICBhcHBlYXJhbmNlOm5vbmU7IGJvcmRlcjoxcHggc29saWQgIzI1MzQ0YzsgYm9yZGVyLXJhZGl1"
        b"czo5cHg7CiAgcG9zaXRpb246cmVsYXRpdmU7IGRpc3BsYXk6ZmxleDsgYWxpZ24taXRlbXM6Y2VudGVyOyBqdXN0aWZ5LWNvbnRlbnQ6Y2VudGVyOwogIHdp"
        b"ZHRoOjEwMCU7IGFzcGVjdC1yYXRpbzoxOyBwYWRkaW5nOjA7IGJhY2tncm91bmQ6IzFhMjYzYjsgY29sb3I6I2RiZWFmZTsKICBjdXJzb3I6cG9pbnRlcjsg"
        b"dG91Y2gtYWN0aW9uOm5vbmU7IHVzZXItc2VsZWN0Om5vbmU7IC13ZWJraXQtdXNlci1zZWxlY3Q6bm9uZTsKICAtd2Via2l0LXRvdWNoLWNhbGxvdXQ6bm9u"
        b"ZTsgdHJhbnNpdGlvbjp0cmFuc2Zvcm0gLjEycywKICBib3JkZXItY29sb3IgLjEycyxmaWx0ZXIgLjEyczsgb3ZlcmZsb3c6dmlzaWJsZTsKfQouY2VsbDpo"
        b"b3ZlciB7IHRyYW5zZm9ybTpzY2FsZSgxLjA0NSk7IGJvcmRlci1jb2xvcjojN2RkM2ZjOyBmaWx0ZXI6YnJpZ2h0bmVzcygxLjEyKTsgei1pbmRleDoyOyB9"
        b"Ci5jZWxsLmVtcHR5OjphZnRlciB7IGNvbnRlbnQ6IiI7IHdpZHRoOjdweDsgaGVpZ2h0OjdweDsgYm9yZGVyLXJhZGl1czo1MCU7IGJhY2tncm91bmQ6IzI2"
        b"MzY1MDsgfQouY2VsbC56b25lIHsgb3V0bGluZToxcHggZGFzaGVkICNhM2U2MzU7IG91dGxpbmUtb2Zmc2V0Oi0zcHg7IH0KLmNlbGwucHJldmlldy1nb29k"
        b"OjphZnRlciwKLmNlbGwucHJldmlldy1iYWQ6OmFmdGVyIHsKICBjb250ZW50OiIiOyBwb3NpdGlvbjphYnNvbHV0ZTsgei1pbmRleDo0OyBpbnNldDoxcHg7"
        b"IGJvcmRlci1yYWRpdXM6OHB4OwogIHdpZHRoOmF1dG87IGhlaWdodDphdXRvOyBkaXNwbGF5OmJsb2NrOwogIHBvaW50ZXItZXZlbnRzOm5vbmU7IG9wYWNp"
        b"dHk6LjU4OyBib3JkZXI6MXB4IHNvbGlkICNmZmZmZmZhODsKICBib3gtc2hhZG93Omluc2V0IDAgMnB4IDAgI2ZmZmZmZmIwLGluc2V0IDAgLTRweCAwICMw"
        b"NzEwMWI1NSwKICAgICAgICAgICAgIDAgM3B4IDdweCAjMDIwNjE3NTU7Cn0KLmNlbGwucHJldmlldy1nb29kOjphZnRlciB7IGJhY2tncm91bmQ6dmFyKC0t"
        b"cHJldmlldy1jb2xvcik7IH0KLmNlbGwucHJldmlldy1iYWQ6OmFmdGVyIHsgYmFja2dyb3VuZDojZWY0NDQ0OyBib3JkZXItY29sb3I6I2ZlY2FjYTsgfQou"
        b"ZHJhZy1naG9zdCB7CiAgcG9zaXRpb246Zml4ZWQ7IHotaW5kZXg6OTk5OTk5OyBwb2ludGVyLWV2ZW50czpub25lOyBkaXNwbGF5OmdyaWQ7IGdhcDo0cHg7"
        b"CiAgb3BhY2l0eTouOTI7IHRyYW5zZm9ybTp0cmFuc2xhdGUoLTUwJSwtNTAlKTsgZmlsdGVyOmRyb3Atc2hhZG93KDAgMTJweCAxOHB4ICMwMjA2MTdhYSk7"
        b"Cn0KLmdob3N0LWJsb2NrIHsKICB3aWR0aDoyOHB4OyBoZWlnaHQ6MjhweDsgYm9yZGVyLXJhZGl1czo3cHg7IGJvcmRlcjoxcHggc29saWQgI2ZmZmZmZjgw"
        b"OwogIGJveC1zaGFkb3c6aW5zZXQgMCAycHggMCAjZmZmZmZmODgsaW5zZXQgMCAtNHB4IDAgIzA3MTAxYjRkLDAgM3B4IDVweCAjMDIwNjE3NjY7Cn0KLmdo"
        b"b3N0LWVtcHR5IHsgd2lkdGg6MjhweDsgaGVpZ2h0OjI4cHg7IH0KLmJsb2NrIHsKICBwb3NpdGlvbjphYnNvbHV0ZTsgaW5zZXQ6MXB4OyBib3JkZXItcmFk"
        b"aXVzOjhweDsgYmFja2dyb3VuZDp2YXIoLS1ibG9jayk7CiAgYm9yZGVyOjFweCBzb2xpZCAjZmZmZmZmMzg7CiAgYm94LXNoYWRvdzppbnNldCAwIDJweCAw"
        b"ICNmZmZmZmY1NSxpbnNldCAwIC00cHggMCAjMDcxMDFiNDQsMCAzcHggN3B4ICMwMjA2MTc2NjsKICBhbmltYXRpb246cGxhY2UgLjE2cyBlYXNlLW91dDsK"
        b"fQpAa2V5ZnJhbWVzIHBsYWNlIHsKICBmcm9tIHsgdHJhbnNmb3JtOnNjYWxlKC43Nik7IGZpbHRlcjpicmlnaHRuZXNzKDEuNSk7IH0KICB0byB7IHRyYW5z"
        b"Zm9ybTpzY2FsZSgxKTsgZmlsdGVyOmJyaWdodG5lc3MoMSk7IH0KfQouZ2VtIHsKICBwb3NpdGlvbjphYnNvbHV0ZTsgcmlnaHQ6MnB4OyB0b3A6LTRweDsg"
        b"ei1pbmRleDozOyBjb2xvcjojZmRlMDQ3OwogIGZvbnQtc2l6ZTpjbGFtcCguNjVyZW0sMnZ3LC45cmVtKTsgbGluZS1oZWlnaHQ6MTsKICB0ZXh0LXNoYWRv"
        b"dzowIDFweCA1cHggI2ZhY2MxNTsKfQouYnJlYWstZnJhZ21lbnQgewogIHBvc2l0aW9uOmFic29sdXRlOyBpbnNldDoxcHg7IHotaW5kZXg6NDsgYm9yZGVy"
        b"LXJhZGl1czo4cHg7CiAgYmFja2dyb3VuZDp2YXIoLS1ibG9jayk7IGJveC1zaGFkb3c6aW5zZXQgMCAycHggMCAjZmZmZmZmNjY7CiAgYW5pbWF0aW9uOnNo"
        b"YXR0ZXIgLjQ4cyBlYXNlLW91dCBmb3J3YXJkczsgcG9pbnRlci1ldmVudHM6bm9uZTsKfQpAa2V5ZnJhbWVzIHNoYXR0ZXIgewogIDAlIHsgb3BhY2l0eTox"
        b"OyB0cmFuc2Zvcm06c2NhbGUoMSkgcm90YXRlKDApOyB9CiAgMzAlIHsgb3BhY2l0eToxOyB0cmFuc2Zvcm06c2NhbGUoMS4wOCkgcm90YXRlKC0zZGVnKTsg"
        b"fQogIDEwMCUgeyBvcGFjaXR5OjA7IHRyYW5zZm9ybTpzY2FsZSguMTYpIHJvdGF0ZSgxOGRlZyk7IH0KfQouc3BhcmsgewogIHBvc2l0aW9uOmFic29sdXRl"
        b"OyB6LWluZGV4OjU7IHdpZHRoOjdweDsgaGVpZ2h0OjdweDsgYm9yZGVyLXJhZGl1czo1MCU7CiAgYmFja2dyb3VuZDojZTBmMmZlOyBwb2ludGVyLWV2ZW50"
        b"czpub25lOyBhbmltYXRpb246c3BhcmsgLjQ4cyBlYXNlLW91dCBmb3J3YXJkczsKfQouc3BhcmsuYSB7IGxlZnQ6MTglOyB0b3A6MjAlOyAtLWR4Oi0xNXB4"
        b"OyAtLWR5Oi0xNnB4OyB9Ci5zcGFyay5iIHsgcmlnaHQ6MTUlOyB0b3A6MjUlOyAtLWR4OjE3cHg7IC0tZHk6LTE0cHg7IGJhY2tncm91bmQ6I2ZhY2MxNTsg"
        b"fQouc3BhcmsuYyB7IGxlZnQ6NTUlOyBib3R0b206MTIlOyAtLWR4OjhweDsgLS1keToxOHB4OyBiYWNrZ3JvdW5kOiNmNDcyYjY7IH0KQGtleWZyYW1lcyBz"
        b"cGFyayB7CiAgMCUgeyBvcGFjaXR5OjE7IHRyYW5zZm9ybTp0cmFuc2xhdGUoMCwwKSBzY2FsZSgxKTsgfQogIDEwMCUgeyBvcGFjaXR5OjA7IHRyYW5zZm9y"
        b"bTp0cmFuc2xhdGUodmFyKC0tZHgpLHZhcigtLWR5KSkgc2NhbGUoLjEpOyB9Cn0KPC9zdHlsZT4KPC9oZWFkPgo8Ym9keT4KPGRpdiBjbGFzcz0ibGF5b3V0"
        b"Ij4KICA8aDI+WW91ciBwaWVjZXM8L2gyPgogIDxkaXYgaWQ9InBpZWNlcyIgY2xhc3M9InBpZWNlcyI+PC9kaXY+CiAgPGRpdiBjbGFzcz0iaGVscCI+Q2xp"
        b"Y2sgYSBwaWVjZSwgdGhlbiBjbGljayBhIHNxdWFyZSDigJQgb3IgZHJhZyBhIHBpZWNlIG9udG8gdGhlIGJvYXJkLjwvZGl2PgogIDxkaXYgY2xhc3M9ImJv"
        b"YXJkLXNoZWxsIj48ZGl2IGlkPSJib2FyZCIgY2xhc3M9ImJvYXJkIj48L2Rpdj48L2Rpdj4KPC9kaXY+CjxzY3JpcHQ+CigoKSA9PiB7CiAgY29uc3Qgcm9v"
        b"dFBpZWNlcyA9IGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwaWVjZXMiKTsKICBjb25zdCByb290Qm9hcmQgPSBkb2N1bWVudC5nZXRFbGVtZW50QnlJZCgi"
        b"Ym9hcmQiKTsKICBjb25zdCBsYXlvdXQgPSBkb2N1bWVudC5xdWVyeVNlbGVjdG9yKCIubGF5b3V0Iik7CiAgbGV0IHJlbmRlckFyZ3MgPSB7fTsKICBsZXQg"
        b"cHJldmlld0NlbGxzID0gW107CiAgbGV0IGRyYWdTdGF0ZSA9IG51bGw7CiAgbGV0IGRyYWdHaG9zdCA9IG51bGw7CiAgbGV0IHBlbmRpbmdTY3JvbGxZID0g"
        b"bnVsbDsKICBsZXQgbGFzdEZyYW1lSGVpZ2h0ID0gMDsKCiAgZnVuY3Rpb24gY2xlYXJQcmV2aWV3KCkgewogICAgZm9yIChjb25zdCBjZWxsIG9mIHByZXZp"
        b"ZXdDZWxscykgewogICAgICBjZWxsLmNsYXNzTGlzdC5yZW1vdmUoInByZXZpZXctZ29vZCIsICJwcmV2aWV3LWJhZCIpOwogICAgICBjZWxsLnN0eWxlLnJl"
        b"bW92ZVByb3BlcnR5KCItLXByZXZpZXctY29sb3IiKTsKICAgIH0KICAgIHByZXZpZXdDZWxscyA9IFtdOwogIH0KCiAgZnVuY3Rpb24gcGllY2VBbmNob3Io"
        b"c2hhcGUpIHsKICAgIGNvbnN0IGN4ID0gc2hhcGUucmVkdWNlKChzdW0sIGNlbGwpID0+IHN1bSArIGNlbGxbMF0sIDApIC8gc2hhcGUubGVuZ3RoOwogICAg"
        b"Y29uc3QgY3kgPSBzaGFwZS5yZWR1Y2UoKHN1bSwgY2VsbCkgPT4gc3VtICsgY2VsbFsxXSwgMCkgLyBzaGFwZS5sZW5ndGg7CiAgICByZXR1cm4gc2hhcGUu"
        b"cmVkdWNlKChiZXN0LCBjZWxsKSA9PiB7CiAgICAgIGNvbnN0IGQgPSAoY2VsbFswXSAtIGN4KSAqKiAyICsgKGNlbGxbMV0gLSBjeSkgKiogMjsKICAgICAg"
        b"Y29uc3QgYmQgPSAoYmVzdFswXSAtIGN4KSAqKiAyICsgKGJlc3RbMV0gLSBjeSkgKiogMjsKICAgICAgcmV0dXJuIGQgPCBiZCB8fCAoZCA9PT0gYmQgJiYg"
        b"KGNlbGxbMV0gPCBiZXN0WzFdIHx8CiAgICAgICAgKGNlbGxbMV0gPT09IGJlc3RbMV0gJiYgY2VsbFswXSA8IGJlc3RbMF0pKSkgPyBjZWxsIDogYmVzdDsK"
        b"ICAgIH0pOwogIH0KCiAgZnVuY3Rpb24gcGllY2VPcmlnaW4odGFyZ2V0Um93LCB0YXJnZXRDb2wsIHNoYXBlKSB7CiAgICBjb25zdCBbYW5jaG9yWCwgYW5j"
        b"aG9yWV0gPSBwaWVjZUFuY2hvcihzaGFwZSk7CiAgICByZXR1cm4gW3RhcmdldFJvdyAtIGFuY2hvclksIHRhcmdldENvbCAtIGFuY2hvclhdOwogIH0KCiAg"
        b"ZnVuY3Rpb24gc2hvd1ByZXZpZXcodGFyZ2V0Um93LCB0YXJnZXRDb2wsIHBpZWNlSW5kZXgpIHsKICAgIGNsZWFyUHJldmlldygpOwogICAgY29uc3QgcGll"
        b"Y2UgPSAocmVuZGVyQXJncy5waWVjZXMgfHwgW10pW3BpZWNlSW5kZXhdOwogICAgaWYgKCFwaWVjZSB8fCAhcGllY2Uuc2hhcGUgfHwgIXBpZWNlLnNoYXBl"
        b"Lmxlbmd0aCkgcmV0dXJuOwogICAgY29uc3QgW3JvdywgY29sXSA9IHBpZWNlT3JpZ2luKHRhcmdldFJvdywgdGFyZ2V0Q29sLCBwaWVjZS5zaGFwZSk7CiAg"
        b"ICBjb25zdCBib2FyZCA9IHJlbmRlckFyZ3MuYm9hcmQgfHwgW107CiAgICBjb25zdCBzaGFwZSA9IHBpZWNlLnNoYXBlOwogICAgY29uc3QgdmFsaWQgPSBz"
        b"aGFwZS5ldmVyeSgoW2R4LCBkeV0pID0+IHsKICAgICAgY29uc3QgciA9IHJvdyArIGR5OwogICAgICBjb25zdCBjID0gY29sICsgZHg7CiAgICAgIHJldHVy"
        b"biByID49IDAgJiYgciA8IDggJiYgYyA+PSAwICYmIGMgPCA4ICYmCiAgICAgICAgICAgICBib2FyZFtyXSAmJiBib2FyZFtyXVtjXSA9PT0gbnVsbDsKICAg"
        b"IH0pOwoKICAgIGZvciAoY29uc3QgW2R4LCBkeV0gb2Ygc2hhcGUpIHsKICAgICAgY29uc3QgciA9IHJvdyArIGR5OwogICAgICBjb25zdCBjID0gY29sICsg"
        b"ZHg7CiAgICAgIGlmIChyIDwgMCB8fCByID49IDggfHwgYyA8IDAgfHwgYyA+PSA4KSBjb250aW51ZTsKICAgICAgY29uc3QgY2VsbCA9IHJvb3RCb2FyZC5x"
        b"dWVyeVNlbGVjdG9yKAogICAgICAgICdbZGF0YS1yb3c9IicgKyByICsgJyJdW2RhdGEtY29sPSInICsgYyArICciXScKICAgICAgKTsKICAgICAgaWYgKCFj"
        b"ZWxsKSBjb250aW51ZTsKICAgICAgY2VsbC5jbGFzc0xpc3QuYWRkKHZhbGlkID8gInByZXZpZXctZ29vZCIgOiAicHJldmlldy1iYWQiKTsKICAgICAgY2Vs"
        b"bC5zdHlsZS5zZXRQcm9wZXJ0eSgiLS1wcmV2aWV3LWNvbG9yIiwgcGllY2UuY29sb3IpOwogICAgICBwcmV2aWV3Q2VsbHMucHVzaChjZWxsKTsKICAgIH0K"
        b"ICB9CgogIGZ1bmN0aW9uIHJlYWRQYWdlU2Nyb2xsKCkgewogICAgdHJ5IHsKICAgICAgY29uc3QgcGFnZSA9IHdpbmRvdy5wYXJlbnQ7CiAgICAgIHJldHVy"
        b"biBNYXRoLm1heCgwLCBwYWdlLnNjcm9sbFkgfHwgcGFnZS5kb2N1bWVudC5kb2N1bWVudEVsZW1lbnQuc2Nyb2xsVG9wIHx8IDApOwogICAgfSBjYXRjaCAo"
        b"XykgewogICAgICByZXR1cm4gbnVsbDsKICAgIH0KICB9CgogIGZ1bmN0aW9uIHJlbWVtYmVyUGFnZVNjcm9sbCgpIHsKICAgIHBlbmRpbmdTY3JvbGxZID0g"
        b"cmVhZFBhZ2VTY3JvbGwoKTsKICAgIGlmIChwZW5kaW5nU2Nyb2xsWSAhPT0gbnVsbCkgewogICAgICB0cnkgeyBzZXNzaW9uU3RvcmFnZS5zZXRJdGVtKCJi"
        b"Yi1wYWdlLXNjcm9sbC15IiwgU3RyaW5nKHBlbmRpbmdTY3JvbGxZKSk7IH0KICAgICAgY2F0Y2ggKF8pIHt9CiAgICB9CiAgfQoKICBmdW5jdGlvbiByZXN0"
        b"b3JlUGFnZVNjcm9sbCgpIHsKICAgIGxldCB5ID0gcGVuZGluZ1Njcm9sbFk7CiAgICBpZiAoeSA9PT0gbnVsbCkgewogICAgICB0cnkgewogICAgICAgIGNv"
        b"bnN0IHN0b3JlZCA9IHNlc3Npb25TdG9yYWdlLmdldEl0ZW0oImJiLXBhZ2Utc2Nyb2xsLXkiKTsKICAgICAgICBpZiAoc3RvcmVkICE9PSBudWxsKSB5ID0g"
        b"TnVtYmVyKHN0b3JlZCk7CiAgICAgICAgc2Vzc2lvblN0b3JhZ2UucmVtb3ZlSXRlbSgiYmItcGFnZS1zY3JvbGwteSIpOwogICAgICB9IGNhdGNoIChfKSB7"
        b"fQogICAgfSBlbHNlIHsKICAgICAgdHJ5IHsgc2Vzc2lvblN0b3JhZ2UucmVtb3ZlSXRlbSgiYmItcGFnZS1zY3JvbGwteSIpOyB9IGNhdGNoIChfKSB7fQog"
        b"ICAgfQogICAgcGVuZGluZ1Njcm9sbFkgPSBudWxsOwogICAgaWYgKCFOdW1iZXIuaXNGaW5pdGUoeSkpIHJldHVybjsKICAgIGNvbnN0IHJlc3RvcmUgPSAo"
        b"KSA9PiB7CiAgICAgIHRyeSB7IHdpbmRvdy5wYXJlbnQuc2Nyb2xsVG8oMCwgeSk7IH0gY2F0Y2ggKF8pIHt9CiAgICB9OwogICAgcmVxdWVzdEFuaW1hdGlv"
        b"bkZyYW1lKCgpID0+IHJlcXVlc3RBbmltYXRpb25GcmFtZShyZXN0b3JlKSk7CiAgICB3aW5kb3cuc2V0VGltZW91dChyZXN0b3JlLCA2MCk7CiAgfQoKICBm"
        b"dW5jdGlvbiBzZW5kKGFjdGlvbikgewogICAgcmVtZW1iZXJQYWdlU2Nyb2xsKCk7CiAgICBhY3Rpb24uaWQgPSBEYXRlLm5vdygpLnRvU3RyaW5nKDM2KSAr"
        b"IE1hdGgucmFuZG9tKCkudG9TdHJpbmcoMzYpLnNsaWNlKDIpOwogICAgd2luZG93LnBhcmVudC5wb3N0TWVzc2FnZSh7CiAgICAgIGlzU3RyZWFtbGl0TWVz"
        b"c2FnZTogdHJ1ZSwKICAgICAgdHlwZTogInN0cmVhbWxpdDpzZXRDb21wb25lbnRWYWx1ZSIsCiAgICAgIHZhbHVlOiBhY3Rpb24KICAgIH0sICIqIik7CiAg"
        b"fQoKICBmdW5jdGlvbiBib2FyZENlbGxBdCh4LCB5KSB7CiAgICBjb25zdCBlbGVtZW50ID0gZG9jdW1lbnQuZWxlbWVudEZyb21Qb2ludCh4LCB5KTsKICAg"
        b"IGNvbnN0IGNlbGwgPSBlbGVtZW50ICYmIGVsZW1lbnQuY2xvc2VzdCA/IGVsZW1lbnQuY2xvc2VzdCgiLmNlbGwiKSA6IG51bGw7CiAgICBpZiAoIWNlbGwg"
        b"fHwgIXJvb3RCb2FyZC5jb250YWlucyhjZWxsKSkgcmV0dXJuIG51bGw7CiAgICByZXR1cm4ge3JvdzpOdW1iZXIoY2VsbC5kYXRhc2V0LnJvdyksIGNvbDpO"
        b"dW1iZXIoY2VsbC5kYXRhc2V0LmNvbCl9OwogIH0KCiAgZnVuY3Rpb24gcmVtb3ZlR2hvc3QoKSB7CiAgICBpZiAoZHJhZ0dob3N0KSBkcmFnR2hvc3QucmVt"
        b"b3ZlKCk7CiAgICBkcmFnR2hvc3QgPSBudWxsOwogIH0KCiAgZnVuY3Rpb24gbWFrZUdob3N0KHBpZWNlLCB4LCB5KSB7CiAgICByZW1vdmVHaG9zdCgpOwog"
        b"ICAgY29uc3Qgc2hhcGUgPSBwaWVjZS5zaGFwZTsKICAgIGNvbnN0IHdpZHRoID0gTWF0aC5tYXgoLi4uc2hhcGUubWFwKGNlbGwgPT4gY2VsbFswXSkpICsg"
        b"MTsKICAgIGNvbnN0IGhlaWdodCA9IE1hdGgubWF4KC4uLnNoYXBlLm1hcChjZWxsID0+IGNlbGxbMV0pKSArIDE7CiAgICBjb25zdCBmaWxsZWQgPSBuZXcg"
        b"U2V0KHNoYXBlLm1hcChjZWxsID0+IGNlbGxbMF0gKyAiLCIgKyBjZWxsWzFdKSk7CiAgICBjb25zdCBnaG9zdCA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQo"
        b"ImRpdiIpOwogICAgZ2hvc3QuY2xhc3NOYW1lID0gImRyYWctZ2hvc3QiOwogICAgZ2hvc3Quc3R5bGUuZ3JpZFRlbXBsYXRlQ29sdW1ucyA9ICJyZXBlYXQo"
        b"IiArIHdpZHRoICsgIiwyOHB4KSI7CiAgICBnaG9zdC5zdHlsZS50cmFuc2Zvcm0gPSAibm9uZSI7CiAgICBmb3IgKGxldCByb3cgPSAwOyByb3cgPCBoZWln"
        b"aHQ7IHJvdysrKSB7CiAgICAgIGZvciAobGV0IGNvbCA9IDA7IGNvbCA8IHdpZHRoOyBjb2wrKykgewogICAgICAgIGNvbnN0IHRpbGUgPSBkb2N1bWVudC5j"
        b"cmVhdGVFbGVtZW50KCJzcGFuIik7CiAgICAgICAgaWYgKGZpbGxlZC5oYXMoY29sICsgIiwiICsgcm93KSkgewogICAgICAgICAgdGlsZS5jbGFzc05hbWUg"
        b"PSAiZ2hvc3QtYmxvY2siOwogICAgICAgICAgdGlsZS5zdHlsZS5iYWNrZ3JvdW5kID0gcGllY2UuY29sb3I7CiAgICAgICAgfSBlbHNlIHsKICAgICAgICAg"
        b"IHRpbGUuY2xhc3NOYW1lID0gImdob3N0LWVtcHR5IjsKICAgICAgICB9CiAgICAgICAgZ2hvc3QuYXBwZW5kQ2hpbGQodGlsZSk7CiAgICAgIH0KICAgIH0K"
        b"ICAgIGRvY3VtZW50LmJvZHkuYXBwZW5kQ2hpbGQoZ2hvc3QpOwogICAgZHJhZ0dob3N0ID0gZ2hvc3Q7CiAgICBwb3NpdGlvbkdob3N0KHgsIHkpOwogIH0K"
        b"CiAgZnVuY3Rpb24gcG9zaXRpb25HaG9zdCh4LCB5KSB7CiAgICBpZiAoIWRyYWdHaG9zdCB8fCAhZHJhZ1N0YXRlKSByZXR1cm47CiAgICBjb25zdCBwaWVj"
        b"ZSA9IChyZW5kZXJBcmdzLnBpZWNlcyB8fCBbXSlbZHJhZ1N0YXRlLmluZGV4XTsKICAgIGlmICghcGllY2UpIHJldHVybjsKICAgIGNvbnN0IFthbmNob3JY"
        b"LCBhbmNob3JZXSA9IHBpZWNlQW5jaG9yKHBpZWNlLnNoYXBlKTsKICAgIGRyYWdHaG9zdC5zdHlsZS5sZWZ0ID0gKHggLSBhbmNob3JYICogMzIgLSAxNCkg"
        b"KyAicHgiOwogICAgZHJhZ0dob3N0LnN0eWxlLnRvcCA9ICh5IC0gYW5jaG9yWSAqIDMyIC0gMTQpICsgInB4IjsKICB9CgogIGZ1bmN0aW9uIG1vdmVHaG9z"
        b"dCh4LCB5KSB7CiAgICBwb3NpdGlvbkdob3N0KHgsIHkpOwogICAgY29uc3QgdGFyZ2V0ID0gYm9hcmRDZWxsQXQoeCwgeSk7CiAgICBpZiAodGFyZ2V0ICYm"
        b"IGRyYWdTdGF0ZSkgc2hvd1ByZXZpZXcodGFyZ2V0LnJvdywgdGFyZ2V0LmNvbCwgZHJhZ1N0YXRlLmluZGV4KTsKICAgIGVsc2UgY2xlYXJQcmV2aWV3KCk7"
        b"CiAgfQoKICBmdW5jdGlvbiBjbGVhckRyYWcoKSB7CiAgICBkcmFnU3RhdGUgPSBudWxsOwogICAgcmVtb3ZlR2hvc3QoKTsKICAgIGNsZWFyUHJldmlldygp"
        b"OwogIH0KCiAgZnVuY3Rpb24gbWFrZVBpZWNlKHBpZWNlLCBpbmRleCwgc2VsZWN0ZWQpIHsKICAgIGNvbnN0IGNhcmQgPSBkb2N1bWVudC5jcmVhdGVFbGVt"
        b"ZW50KCJkaXYiKTsKICAgIGNhcmQuY2xhc3NOYW1lID0gInBpZWNlLWNhcmQiICsgKHNlbGVjdGVkID09PSBpbmRleCA/ICIgc2VsZWN0ZWQiIDogIiIpOwog"
        b"ICAgY2FyZC5zZXRBdHRyaWJ1dGUoInJvbGUiLCAiYnV0dG9uIik7CiAgICBjYXJkLnNldEF0dHJpYnV0ZSgidGFiaW5kZXgiLCAiMCIpOwogICAgY2FyZC5z"
        b"ZXRBdHRyaWJ1dGUoImFyaWEtbGFiZWwiLCAiU2VsZWN0IHBpZWNlICIgKyAoaW5kZXggKyAxKSArICIgb3IgZHJhZyBpdCBvbnRvIHRoZSBib2FyZCIpOwog"
        b"ICAgY2FyZC5kcmFnZ2FibGUgPSBmYWxzZTsKCiAgICBjYXJkLmFkZEV2ZW50TGlzdGVuZXIoInBvaW50ZXJkb3duIiwgZXZlbnQgPT4gewogICAgICBpZiAo"
        b"IWV2ZW50LmlzUHJpbWFyeSB8fCAoZXZlbnQucG9pbnRlclR5cGUgPT09ICJtb3VzZSIgJiYgZXZlbnQuYnV0dG9uICE9PSAwKSkgcmV0dXJuOwogICAgICBk"
        b"cmFnU3RhdGUgPSB7CiAgICAgICAgaWQ6ZXZlbnQucG9pbnRlcklkLCBpbmRleDppbmRleCwgY2FyZDpjYXJkLAogICAgICAgIHN0YXJ0WDpldmVudC5jbGll"
        b"bnRYLCBzdGFydFk6ZXZlbnQuY2xpZW50WSwgZHJhZ2dpbmc6ZmFsc2UKICAgICAgfTsKICAgICAgdHJ5IHsgY2FyZC5zZXRQb2ludGVyQ2FwdHVyZShldmVu"
        b"dC5wb2ludGVySWQpOyB9IGNhdGNoIChfKSB7fQogICAgfSk7CiAgICBjYXJkLmFkZEV2ZW50TGlzdGVuZXIoInBvaW50ZXJtb3ZlIiwgZXZlbnQgPT4gewog"
        b"ICAgICBpZiAoIWRyYWdTdGF0ZSB8fCBkcmFnU3RhdGUuaWQgIT09IGV2ZW50LnBvaW50ZXJJZCkgcmV0dXJuOwogICAgICBjb25zdCBkaXN0YW5jZSA9IE1h"
        b"dGguaHlwb3QoZXZlbnQuY2xpZW50WCAtIGRyYWdTdGF0ZS5zdGFydFgsCiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICBldmVudC5jbGllbnRZ"
        b"IC0gZHJhZ1N0YXRlLnN0YXJ0WSk7CiAgICAgIGlmICghZHJhZ1N0YXRlLmRyYWdnaW5nICYmIGRpc3RhbmNlID49IDcpIHsKICAgICAgICBkcmFnU3RhdGUu"
        b"ZHJhZ2dpbmcgPSB0cnVlOwogICAgICAgIG1ha2VHaG9zdChwaWVjZSwgZXZlbnQuY2xpZW50WCwgZXZlbnQuY2xpZW50WSk7CiAgICAgIH0KICAgICAgaWYg"
        b"KGRyYWdTdGF0ZS5kcmFnZ2luZykgewogICAgICAgIGV2ZW50LnByZXZlbnREZWZhdWx0KCk7CiAgICAgICAgbW92ZUdob3N0KGV2ZW50LmNsaWVudFgsIGV2"
        b"ZW50LmNsaWVudFkpOwogICAgICB9CiAgICB9KTsKICAgIGNhcmQuYWRkRXZlbnRMaXN0ZW5lcigicG9pbnRlcnVwIiwgZXZlbnQgPT4gewogICAgICBpZiAo"
        b"IWRyYWdTdGF0ZSB8fCBkcmFnU3RhdGUuaWQgIT09IGV2ZW50LnBvaW50ZXJJZCkgcmV0dXJuOwogICAgICBjb25zdCB3YXNEcmFnZ2luZyA9IGRyYWdTdGF0"
        b"ZS5kcmFnZ2luZzsKICAgICAgY29uc3QgcGllY2VJbmRleCA9IGRyYWdTdGF0ZS5pbmRleDsKICAgICAgY29uc3QgdGFyZ2V0ID0gd2FzRHJhZ2dpbmcgPyBi"
        b"b2FyZENlbGxBdChldmVudC5jbGllbnRYLCBldmVudC5jbGllbnRZKSA6IG51bGw7CiAgICAgIGlmICh3YXNEcmFnZ2luZyAmJiB0YXJnZXQpIHsKICAgICAg"
        b"ICBzZW5kKHthY3Rpb246ImRyb3AiLCBwaWVjZTpwaWVjZUluZGV4LCByb3c6dGFyZ2V0LnJvdywgY29sOnRhcmdldC5jb2x9KTsKICAgICAgfSBlbHNlIGlm"
        b"ICghd2FzRHJhZ2dpbmcpIHsKICAgICAgICBzZW5kKHthY3Rpb246InNlbGVjdCIsIHBpZWNlOnBpZWNlSW5kZXh9KTsKICAgICAgfQogICAgICB0cnkgeyBj"
        b"YXJkLnJlbGVhc2VQb2ludGVyQ2FwdHVyZShldmVudC5wb2ludGVySWQpOyB9IGNhdGNoIChfKSB7fQogICAgICBjbGVhckRyYWcoKTsKICAgIH0pOwogICAg"
        b"Y2FyZC5hZGRFdmVudExpc3RlbmVyKCJwb2ludGVyY2FuY2VsIiwgZXZlbnQgPT4gewogICAgICBpZiAoZHJhZ1N0YXRlICYmIGRyYWdTdGF0ZS5pZCA9PT0g"
        b"ZXZlbnQucG9pbnRlcklkKSBjbGVhckRyYWcoKTsKICAgIH0pOwogICAgY2FyZC5hZGRFdmVudExpc3RlbmVyKCJjbGljayIsIGV2ZW50ID0+IHsKICAgICAg"
        b"aWYgKGV2ZW50LmRldGFpbCA9PT0gMCkgc2VuZCh7YWN0aW9uOiJzZWxlY3QiLCBwaWVjZTppbmRleH0pOwogICAgfSk7CiAgICBjYXJkLmFkZEV2ZW50TGlz"
        b"dGVuZXIoImtleWRvd24iLCBldmVudCA9PiB7CiAgICAgIGlmIChldmVudC5rZXkgPT09ICJFbnRlciIgfHwgZXZlbnQua2V5ID09PSAiICIpIHsKICAgICAg"
        b"ICBldmVudC5wcmV2ZW50RGVmYXVsdCgpOwogICAgICAgIHNlbmQoe2FjdGlvbjoic2VsZWN0IiwgcGllY2U6aW5kZXh9KTsKICAgICAgfQogICAgfSk7Cgog"
        b"ICAgY29uc3QgbmFtZSA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoImRpdiIpOwogICAgbmFtZS5jbGFzc05hbWUgPSAicGllY2UtbmFtZSI7CiAgICBuYW1l"
        b"LnRleHRDb250ZW50ID0gIlBJRUNFICIgKyAoaW5kZXggKyAxKTsKICAgIGNhcmQuYXBwZW5kQ2hpbGQobmFtZSk7CgogICAgY29uc3Qgc2hhcGUgPSBwaWVj"
        b"ZS5zaGFwZTsKICAgIGNvbnN0IHdpZHRoID0gTWF0aC5tYXgoLi4uc2hhcGUubWFwKGNlbGwgPT4gY2VsbFswXSkpICsgMTsKICAgIGNvbnN0IGhlaWdodCA9"
        b"IE1hdGgubWF4KC4uLnNoYXBlLm1hcChjZWxsID0+IGNlbGxbMV0pKSArIDE7CiAgICBjb25zdCBmaWxsZWQgPSBuZXcgU2V0KHNoYXBlLm1hcChjZWxsID0+"
        b"IGNlbGxbMF0gKyAiLCIgKyBjZWxsWzFdKSk7CiAgICBjb25zdCBncmlkID0gZG9jdW1lbnQuY3JlYXRlRWxlbWVudCgiZGl2Iik7CiAgICBncmlkLmNsYXNz"
        b"TmFtZSA9ICJwaWVjZS1zaGFwZSI7CiAgICBncmlkLnN0eWxlLmdyaWRUZW1wbGF0ZUNvbHVtbnMgPSAicmVwZWF0KCIgKyB3aWR0aCArICIsMjBweCkiOwog"
        b"ICAgZm9yIChsZXQgeSA9IDA7IHkgPCBoZWlnaHQ7IHkrKykgewogICAgICBmb3IgKGxldCB4ID0gMDsgeCA8IHdpZHRoOyB4KyspIHsKICAgICAgICBjb25z"
        b"dCB0aWxlID0gZG9jdW1lbnQuY3JlYXRlRWxlbWVudCgic3BhbiIpOwogICAgICAgIGlmIChmaWxsZWQuaGFzKHggKyAiLCIgKyB5KSkgewogICAgICAgICAg"
        b"dGlsZS5jbGFzc05hbWUgPSAibWluaS1ibG9jayI7CiAgICAgICAgICB0aWxlLnN0eWxlLmJhY2tncm91bmQgPSBwaWVjZS5jb2xvcjsKICAgICAgICB9IGVs"
        b"c2UgewogICAgICAgICAgdGlsZS5jbGFzc05hbWUgPSAibWluaS1lbXB0eSI7CiAgICAgICAgfQogICAgICAgIGdyaWQuYXBwZW5kQ2hpbGQodGlsZSk7CiAg"
        b"ICAgIH0KICAgIH0KICAgIGNhcmQuYXBwZW5kQ2hpbGQoZ3JpZCk7CiAgICByZXR1cm4gY2FyZDsKICB9CgogIGZ1bmN0aW9uIHNldEZyYW1lSGVpZ2h0KCkg"
        b"ewogICAgY29uc3QgaGVpZ2h0ID0gTWF0aC5jZWlsKGxheW91dC5nZXRCb3VuZGluZ0NsaWVudFJlY3QoKS5oZWlnaHQgKyA0KTsKICAgIGlmIChoZWlnaHQg"
        b"PiAwICYmIGhlaWdodCAhPT0gbGFzdEZyYW1lSGVpZ2h0KSB7CiAgICAgIGxhc3RGcmFtZUhlaWdodCA9IGhlaWdodDsKICAgICAgd2luZG93LnBhcmVudC5w"
        b"b3N0TWVzc2FnZSh7CiAgICAgICAgaXNTdHJlYW1saXRNZXNzYWdlOnRydWUsIHR5cGU6InN0cmVhbWxpdDpzZXRGcmFtZUhlaWdodCIsIGhlaWdodDpoZWln"
        b"aHQKICAgICAgfSwgIioiKTsKICAgIH0KICB9CgogIGZ1bmN0aW9uIHJlbmRlcihhcmdzKSB7CiAgICByZW5kZXJBcmdzID0gYXJncyB8fCB7fTsKICAgIHJv"
        b"b3RQaWVjZXMuaW5uZXJIVE1MID0gIiI7CiAgICByb290Qm9hcmQuaW5uZXJIVE1MID0gIiI7CiAgICBjbGVhckRyYWcoKTsKCiAgICBjb25zdCBwaWVjZXMg"
        b"PSByZW5kZXJBcmdzLnBpZWNlcyB8fCBbXTsKICAgIHBpZWNlcy5mb3JFYWNoKChwaWVjZSwgaW5kZXgpID0+IHsKICAgICAgaWYgKHBpZWNlKSB7CiAgICAg"
        b"ICAgcm9vdFBpZWNlcy5hcHBlbmRDaGlsZChtYWtlUGllY2UocGllY2UsIGluZGV4LCByZW5kZXJBcmdzLnNlbGVjdGVkKSk7CiAgICAgIH0gZWxzZSB7CiAg"
        b"ICAgICAgY29uc3QgdXNlZCA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoImRpdiIpOwogICAgICAgIHVzZWQuY2xhc3NOYW1lID0gInBpZWNlLWNhcmQgdXNl"
        b"ZCI7CiAgICAgICAgdXNlZC5pbm5lckhUTUwgPSAnPGRpdiBjbGFzcz0icGllY2UtbmFtZSI+VVNFRDwvZGl2Pic7CiAgICAgICAgcm9vdFBpZWNlcy5hcHBl"
        b"bmRDaGlsZCh1c2VkKTsKICAgICAgfQogICAgfSk7CgogICAgY29uc3QgYm9hcmQgPSByZW5kZXJBcmdzLmJvYXJkIHx8IFtdOwogICAgY29uc3QgZ2VtcyA9"
        b"IG5ldyBTZXQoKHJlbmRlckFyZ3MuZ2VtcyB8fCBbXSkubWFwKGNlbGwgPT4gY2VsbFswXSArICIsIiArIGNlbGxbMV0pKTsKICAgIGNvbnN0IHpvbmVzID0g"
        b"bmV3IFNldCgocmVuZGVyQXJncy56b25lX2NlbGxzIHx8IFtdKS5tYXAoY2VsbCA9PiBjZWxsWzBdICsgIiwiICsgY2VsbFsxXSkpOwogICAgY29uc3QgYnJl"
        b"YWtNYXAgPSBuZXcgTWFwKChyZW5kZXJBcmdzLmJyZWFrX2Z4IHx8IFtdKS5tYXAoY2VsbCA9PiBbCiAgICAgIGNlbGwuciArICIsIiArIGNlbGwuYywgY2Vs"
        b"bAogICAgXSkpOwoKICAgIGZvciAobGV0IHJvdyA9IDA7IHJvdyA8IDg7IHJvdysrKSB7CiAgICAgIGZvciAobGV0IGNvbCA9IDA7IGNvbCA8IDg7IGNvbCsr"
        b"KSB7CiAgICAgICAgY29uc3Qga2V5ID0gcm93ICsgIiwiICsgY29sOwogICAgICAgIGNvbnN0IHZhbHVlID0gYm9hcmRbcm93XSA/IGJvYXJkW3Jvd11bY29s"
        b"XSA6IG51bGw7CiAgICAgICAgY29uc3QgY2VsbCA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoImJ1dHRvbiIpOwogICAgICAgIGNlbGwudHlwZSA9ICJidXR0"
        b"b24iOwogICAgICAgIGNlbGwuY2xhc3NOYW1lID0gImNlbGwiICsgKHZhbHVlID8gIiIgOiAiIGVtcHR5IikgKwogICAgICAgICAgKHpvbmVzLmhhcyhrZXkp"
        b"ID8gIiB6b25lIiA6ICIiKTsKICAgICAgICBjZWxsLmRhdGFzZXQucm93ID0gU3RyaW5nKHJvdyk7CiAgICAgICAgY2VsbC5kYXRhc2V0LmNvbCA9IFN0cmlu"
        b"Zyhjb2wpOwogICAgICAgIGNlbGwuc2V0QXR0cmlidXRlKCJhcmlhLWxhYmVsIiwgIlJvdyAiICsgKHJvdyArIDEpICsgIiwgY29sdW1uICIgKyAoY29sICsg"
        b"MSkpOwogICAgICAgIGlmICh2YWx1ZSkgewogICAgICAgICAgY29uc3QgYmxvY2sgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJzcGFuIik7CiAgICAgICAg"
        b"ICBibG9jay5jbGFzc05hbWUgPSAiYmxvY2siOwogICAgICAgICAgYmxvY2suc3R5bGUuc2V0UHJvcGVydHkoIi0tYmxvY2siLCB2YWx1ZSk7CiAgICAgICAg"
        b"ICBjZWxsLmFwcGVuZENoaWxkKGJsb2NrKTsKICAgICAgICB9CiAgICAgICAgaWYgKGdlbXMuaGFzKGtleSkpIHsKICAgICAgICAgIGNvbnN0IGdlbSA9IGRv"
        b"Y3VtZW50LmNyZWF0ZUVsZW1lbnQoInNwYW4iKTsKICAgICAgICAgIGdlbS5jbGFzc05hbWUgPSAiZ2VtIjsKICAgICAgICAgIGdlbS50ZXh0Q29udGVudCA9"
        b"ICLil4YiOwogICAgICAgICAgY2VsbC5hcHBlbmRDaGlsZChnZW0pOwogICAgICAgIH0KCiAgICAgICAgY29uc3QgYnJva2VuID0gYnJlYWtNYXAuZ2V0KGtl"
        b"eSk7CiAgICAgICAgaWYgKGJyb2tlbikgewogICAgICAgICAgY29uc3QgZnJhZ21lbnQgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJzcGFuIik7CiAgICAg"
        b"ICAgICBmcmFnbWVudC5jbGFzc05hbWUgPSAiYnJlYWstZnJhZ21lbnQiOwogICAgICAgICAgZnJhZ21lbnQuc3R5bGUuc2V0UHJvcGVydHkoIi0tYmxvY2si"
        b"LCBicm9rZW4uY29sb3IpOwogICAgICAgICAgY2VsbC5hcHBlbmRDaGlsZChmcmFnbWVudCk7CiAgICAgICAgICBmb3IgKGNvbnN0IGxldHRlciBvZiBbImEi"
        b"LCAiYiIsICJjIl0pIHsKICAgICAgICAgICAgY29uc3Qgc3BhcmsgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJpIik7CiAgICAgICAgICAgIHNwYXJrLmNs"
        b"YXNzTmFtZSA9ICJzcGFyayAiICsgbGV0dGVyOwogICAgICAgICAgICBjZWxsLmFwcGVuZENoaWxkKHNwYXJrKTsKICAgICAgICAgIH0KICAgICAgICB9Cgog"
        b"ICAgICAgIGNlbGwuYWRkRXZlbnRMaXN0ZW5lcigicG9pbnRlcmVudGVyIiwgKCkgPT4gewogICAgICAgICAgaWYgKHJlbmRlckFyZ3Muc2VsZWN0ZWQgIT09"
        b"IG51bGwgJiYgcmVuZGVyQXJncy5zZWxlY3RlZCAhPT0gdW5kZWZpbmVkKSB7CiAgICAgICAgICAgIHNob3dQcmV2aWV3KHJvdywgY29sLCByZW5kZXJBcmdz"
        b"LnNlbGVjdGVkKTsKICAgICAgICAgIH0KICAgICAgICB9KTsKICAgICAgICBjZWxsLmFkZEV2ZW50TGlzdGVuZXIoInBvaW50ZXJkb3duIiwgKCkgPT4gewog"
        b"ICAgICAgICAgaWYgKHJlbmRlckFyZ3Muc2VsZWN0ZWQgIT09IG51bGwgJiYgcmVuZGVyQXJncy5zZWxlY3RlZCAhPT0gdW5kZWZpbmVkKSB7CiAgICAgICAg"
        b"ICAgIHNob3dQcmV2aWV3KHJvdywgY29sLCByZW5kZXJBcmdzLnNlbGVjdGVkKTsKICAgICAgICAgIH0KICAgICAgICB9KTsKICAgICAgICBjZWxsLmFkZEV2"
        b"ZW50TGlzdGVuZXIoImNsaWNrIiwgZXZlbnQgPT4gewogICAgICAgICAgaWYgKGV2ZW50LmRldGFpbCA9PT0gMCB8fCBldmVudC5kZXRhaWwgPiAwKSB7CiAg"
        b"ICAgICAgICAgIGNsZWFyUHJldmlldygpOwogICAgICAgICAgICBzZW5kKHthY3Rpb246InBsYWNlIiwgcm93OnJvdywgY29sOmNvbH0pOwogICAgICAgICAg"
        b"fQogICAgICAgIH0pOwogICAgICAgIHJvb3RCb2FyZC5hcHBlbmRDaGlsZChjZWxsKTsKICAgICAgfQogICAgfQoKICAgIHJlcXVlc3RBbmltYXRpb25GcmFt"
        b"ZSgoKSA9PiB7CiAgICAgIHNldEZyYW1lSGVpZ2h0KCk7CiAgICAgIHJlc3RvcmVQYWdlU2Nyb2xsKCk7CiAgICB9KTsKICB9CgogIHJvb3RCb2FyZC5hZGRF"
        b"dmVudExpc3RlbmVyKCJwb2ludGVybGVhdmUiLCAoKSA9PiB7CiAgICBpZiAoIWRyYWdTdGF0ZSB8fCAhZHJhZ1N0YXRlLmRyYWdnaW5nKSBjbGVhclByZXZp"
        b"ZXcoKTsKICB9KTsKICBpZiAoIlJlc2l6ZU9ic2VydmVyIiBpbiB3aW5kb3cpIHsKICAgIG5ldyBSZXNpemVPYnNlcnZlcihzZXRGcmFtZUhlaWdodCkub2Jz"
        b"ZXJ2ZShsYXlvdXQpOwogIH0KICB3aW5kb3cuYWRkRXZlbnRMaXN0ZW5lcigicmVzaXplIiwgc2V0RnJhbWVIZWlnaHQpOwogIHdpbmRvdy5hZGRFdmVudExp"
        b"c3RlbmVyKCJtZXNzYWdlIiwgZXZlbnQgPT4gewogICAgaWYgKGV2ZW50LmRhdGEgJiYgZXZlbnQuZGF0YS50eXBlID09PSAic3RyZWFtbGl0OnJlbmRlciIp"
        b"IHsKICAgICAgcmVuZGVyKGV2ZW50LmRhdGEuYXJncyB8fCB7fSk7CiAgICB9CiAgfSk7CgogIHdpbmRvdy5wYXJlbnQucG9zdE1lc3NhZ2UoewogICAgaXNT"
        b"dHJlYW1saXRNZXNzYWdlOnRydWUsCiAgICB0eXBlOiJzdHJlYW1saXQ6Y29tcG9uZW50UmVhZHkiLAogICAgYXBpVmVyc2lvbjoxCiAgfSwgIioiKTsKfSko"
        b"KTsKPC9zY3JpcHQ+CjwvYm9keT4KPC9odG1sPgoK"
    )
)
COMPONENT_DIR = Path(tempfile.gettempdir()) / (
    "blockblast_ui_" + hashlib.sha256(_COMPONENT_HTML).hexdigest()[:12]
)
COMPONENT_DIR.mkdir(parents=True, exist_ok=True)
_COMPONENT_INDEX = COMPONENT_DIR / "index.html"
if not _COMPONENT_INDEX.is_file():
    _COMPONENT_INDEX.write_bytes(_COMPONENT_HTML)

BLOCK_UI = components.declare_component(
    "block_blast_game_ui",
    path=str(COMPONENT_DIR),
)

CAMPAIGNS = [
    "Neon Garden", "Crystal Caverns", "Solar Foundry", "Moonlit Circuit",
    "Ember Archives", "Aurora Vault", "Quantum Reef", "Starfall Citadel",
    "Obsidian Orbit", "Prism Nexus", "Singularity Crown",
]
SHAPES = [
    [(0,0),(1,0),(2,0),(3,0)], [(0,0),(0,1),(0,2),(1,2)],
    [(0,0),(1,0),(0,1),(1,1)], [(0,0),(1,0),(2,0),(1,1)],
    [(1,0),(2,0),(0,1),(1,1)], [(1,0),(0,1),(1,1),(2,1),(1,2)],
    [(0,0),(1,0),(2,0),(2,1),(2,2)], [(0,0),(0,1),(0,2)],
    [(0,0),(1,0),(2,0),(0,1),(0,2)], [(0,0),(1,0),(1,1),(2,1)],
]
COLORS = ["#38bdf8","#f472b6","#a78bfa","#34d399",
          "#fb923c","#facc15","#60a5fa","#fb7185"]
ICONS = dict(zip(COLORS, ["🟦","🩷","🟪","🟩","🟧","🟨","🔹","🟥"]))
OBJECTIVES = ["SCORE SPRINT","GEM HUNT","ZONE BREAK",
              "LINE QUOTA","TREASURE RUN","COMBO CHALLENGE"]
ZONES = [(0,4,0,4,"NORTHWEST"),(0,4,4,8,"NORTHEAST"),
         (4,8,0,4,"SOUTHWEST"),(4,8,4,8,"SOUTHEAST")]

st.markdown("""
<style>
.stApp {
  background:radial-gradient(circle at 12% 2%,#172849 0,transparent 28%),
             linear-gradient(145deg,#080d19,#101a2e 58%,#0b1020);
  color:#f1f5f9;
}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1180px;padding-top:1rem}
div[data-testid="stButton"]>button{
  border:1px solid #31425f;border-radius:14px;color:#f1f5f9;
  background:linear-gradient(145deg,#18253d,#111b2d);
  min-height:2.55rem;font-weight:700;transition:.12s ease;
}
div[data-testid="stButton"]>button:hover{
  border-color:#38bdf8;color:white;transform:translateY(-1px)
}
div[data-testid="stButton"]>button[kind="primary"]{
  background:linear-gradient(135deg,#2563eb,#0e7490);border-color:#38bdf8
}
.hero{text-align:center;padding:.65rem 0 .25rem}
.eyebrow{color:#38bdf8;text-transform:uppercase;font-size:.77rem;
  font-weight:850;letter-spacing:.18em}
.subtitle,.hint{color:#94a3b8}
.panel{padding:.85rem 1rem;border-radius:17px;border:1px solid #273752;
  background:rgba(17,26,45,.94);margin:.35rem 0 .7rem}
.goal-title{color:#f1f5f9;font-size:.87rem;font-weight:850;letter-spacing:.06em}
.goal-copy{color:#c3cee0;font-size:.92rem;margin-top:.25rem}
.fx{display:inline-block;padding:.5rem 1rem;margin:.15rem 0 .6rem;
  border:1px solid #3b82f6;border-radius:999px;color:#e0f2fe;
  background:#14233d;animation:pop .46s cubic-bezier(.2,.8,.2,1)}
@keyframes pop{
  0%{opacity:0;transform:scale(.7) translateY(8px)}
  65%{opacity:1;transform:scale(1.09) translateY(-2px)}
  100%{opacity:1;transform:scale(1) translateY(0)}
}
.board-wrap{width:min(100%,590px);margin:.4rem auto 1rem}
.board{
  display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:5px;
  padding:9px;border:1px solid #2c3c58;border-radius:21px;
  background:linear-gradient(145deg,#121c30,#0d1729);
  box-shadow:0 18px 50px #02061788;
}
.cell{
  aspect-ratio:1;position:relative;display:flex;align-items:center;
  justify-content:center;box-sizing:border-box;overflow:hidden;
  border-radius:9px;text-decoration:none;color:#dbeafe;
  background:#1a263b;border:1px solid #25344c;
  transition:transform .12s ease,border-color .12s ease,filter .12s ease;
  font-size:clamp(.8rem,2vw,1.25rem);font-weight:800;
}
.cell:hover{transform:scale(1.04);border-color:#7dd3fc;filter:brightness(1.12)}
.cell.filled{
  background:linear-gradient(145deg,color-mix(in srgb,var(--block) 86%,white),
                                      var(--block) 68%,color-mix(in srgb,var(--block) 72%,#101827));
  border:1px solid #ffffff38;
  box-shadow:inset 0 2px 0 #ffffff55,inset 0 -4px 0 #07101b44,0 3px 7px #02061766;
}
.cell.zone{outline:1px dashed #a3e635;outline-offset:-3px}
.gem{position:absolute;right:3px;top:1px;font-size:.75rem;
  color:#fde047;text-shadow:0 1px 5px #facc15}
.break-fragment{
  position:absolute;inset:1px;border-radius:8px;background:var(--block);
  box-shadow:inset 0 2px 0 #ffffff66;
  animation:shatter .48s ease-out forwards;pointer-events:none
}
@keyframes shatter{
  0%{opacity:1;transform:scale(1) rotate(0)}
  30%{opacity:1;transform:scale(1.08) rotate(-3deg)}
  100%{opacity:0;transform:scale(.16) rotate(18deg)}
}
.spark{
  position:absolute;width:7px;height:7px;border-radius:50%;
  background:#e0f2fe;pointer-events:none;animation:spark .48s ease-out forwards
}
.spark.s1{left:18%;top:20%;--dx:-15px;--dy:-16px}
.spark.s2{right:15%;top:25%;--dx:17px;--dy:-14px;background:#facc15}
.spark.s3{left:55%;bottom:12%;--dx:8px;--dy:18px;background:#f472b6}
@keyframes spark{
  0%{opacity:1;transform:translate(0,0) scale(1)}
  100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.1)}
}
.pieces{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  gap:12px;max-width:760px;margin:.4rem auto 1rem}
.piece-card{
  min-height:118px;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:9px;padding:10px;border-radius:16px;
  border:1px solid #2b3c58;background:linear-gradient(145deg,#131f34,#0e1728);
  color:#e2e8f0;text-decoration:none;cursor:grab;user-select:none;
  box-shadow:0 8px 22px #02061755
}
.piece-card-link{display:block;color:inherit;text-decoration:none}
.piece-card:hover{border-color:#38bdf8;transform:translateY(-2px)}
.piece-card.selected{border:2px solid #38bdf8;box-shadow:0 0 18px #0ea5e955}
.piece-card.used{opacity:.38;cursor:default}
.piece-name{font-size:.7rem;letter-spacing:.13em;color:#94a3b8;font-weight:800}
.piece-shape{display:grid;gap:3px}
.mini-block{width:19px;height:19px;border-radius:5px;
  box-shadow:inset 0 2px 0 #ffffff66,0 2px 4px #0005}
.mini-empty{width:19px;height:19px}
.menu-art{display:grid;grid-template-columns:repeat(3,54px);
  grid-template-rows:repeat(3,54px);gap:8px;justify-content:center;
  margin:1rem auto 1.4rem}
.menu-block{border-radius:13px;box-shadow:inset 0 3px 0 #ffffff55,0 6px 14px #0006}
.statbox{padding:.8rem;border:1px solid #263650;border-radius:15px;
  background:#111a2d}
</style>
""", unsafe_allow_html=True)


def default_state():
    return {
        "screen":"menu","mode":None,"high_score":0,"total_gems":0,
        "unlocked_campaign":1,"progress_campaign":1,"progress_level":1,
        "all_campaigns_complete":False,"resume_run":None,"effect":None,
        "last_nonce":None,
    }


if "block_blast" not in st.session_state:
    st.session_state.block_blast = default_state()
g = st.session_state.block_blast


def make_spec(campaign, level):
    n = (campaign-1)*100 + level
    d = n-1
    kind = ("score","gems","zone","lines","hybrid","combo")[(level-1)%6]
    s = {"kind":kind,"moves":max(12,20-d//16),
         "name":OBJECTIVES[(level-1)%6]}
    if kind == "score":
        s["score_goal"] = 55+min(145,int(d*1.15))
    elif kind == "gems":
        s["gem_goal"] = 2+min(6,d//18)
    elif kind == "zone":
        s["zone_goal"] = 6+min(22,d//5)
        s["zone"] = ZONES[(n-1)%4]
    elif kind == "lines":
        s["line_goal"] = 2+min(8,d//14)
    elif kind == "hybrid":
        s["score_goal"] = 35+min(95,d)
        s["gem_goal"] = 1+min(4,d//25)
    else:
        s["combo_goal"] = 2+min(1,d//45)
    return s


def deal_pieces():
    return [{"shape":random.choice(SHAPES),"color":random.choice(COLORS)}
            for _ in range(3)]


def checkpoint():
    if g.get("screen") != "game" or g.get("mode") != "campaign":
        return
    g["resume_run"] = {
        "campaign":g["campaign"],"level":g["level"],
        "board":g["board"],"pieces":g["pieces"],"score":g["score"],
        "moves_used":g["moves_used"],"gems":[list(p) for p in g["gems"]],
        "gems_collected":g["gems_collected"],
        "zone_progress":g["zone_progress"],
        "lines_cleared":g["lines_cleared"],"best_combo":g["best_combo"],
        "selected":g["selected"],"status":g["status"],
    }
    g["progress_campaign"],g["progress_level"] = g["campaign"],g["level"]


def start_game(mode,campaign=None,level=None,resume=None):
    c = campaign or g["progress_campaign"]
    lv = level or g["progress_level"]
    g.update({
        "screen":"game","mode":mode,"score":0,
        "board":[[None]*8 for _ in range(8)],"pieces":deal_pieces(),
        "selected":None,"status":"Select a piece, then place it on the board.",
        "effect":None,"break_fx":[],"moves_used":0,"lines_cleared":0,
        "best_combo":0,"gems_collected":0,"zone_progress":0,
        "gems":set(),"zone":None,"zone_cells":set(),"result_kind":None,
    })
    if mode == "endless":
        g["campaign"],g["level"],g["spec"] = None,None,None
        return

    g["campaign"],g["level"],g["spec"] = c,lv,make_spec(c,lv)
    spec = g["spec"]
    if spec["kind"] in ("gems","hybrid"):
        count = min(12,spec["gem_goal"]+2)
        rng = random.Random(c*100003+lv*8731+41)
        g["gems"] = set(rng.sample([(r,col) for r in range(8)
                                    for col in range(8)],count))
    if spec["kind"] == "zone":
        g["zone"] = spec["zone"]
        r0,r1,c0,c1,_ = g["zone"]
        g["zone_cells"] = {(r,col) for r in range(r0,r1)
                           for col in range(c0,c1)}

    if resume:
        try:
            board,pieces = resume["board"],resume["pieces"]
            if len(board)!=8 or any(len(row)!=8 for row in board) or len(pieces)!=3:
                raise ValueError("Invalid saved board")
            g["board"],g["pieces"] = board,pieces
            g["score"] = max(0,int(resume.get("score",0)))
            g["moves_used"] = max(0,int(resume.get("moves_used",0)))
            g["gems"] = {tuple(p) for p in resume.get("gems",[])}
            g["gems_collected"] = max(0,int(resume.get("gems_collected",0)))
            g["zone_progress"] = max(0,int(resume.get("zone_progress",0)))
            g["lines_cleared"] = max(0,int(resume.get("lines_cleared",0)))
            g["best_combo"] = max(0,int(resume.get("best_combo",0)))
            i = resume.get("selected")
            if i in (0,1,2) and g["pieces"][i]:
                g["selected"] = i
            g["status"] = resume.get("status","Progress restored.")
        except (KeyError,TypeError,ValueError,IndexError):
            g["board"],g["pieces"] = [[None]*8 for _ in range(8)],deal_pieces()
            g["selected"],g["score"],g["moves_used"] = None,0,0
            g["status"] = "Save couldn't be restored; this level restarted."
    else:
        g["resume_run"] = None
        if g["all_campaigns_complete"]:
            g["all_campaigns_complete"] = False

    g["progress_campaign"],g["progress_level"] = c,lv
    checkpoint()


def can_place(shape,row,col):
    for dx,dy in shape:
        r,c = row+dy,col+dx
        if not (0<=r<8 and 0<=c<8) or g["board"][r][c] is not None:
            return False
    return True


def piece_anchor(shape):
    """Choose the occupied tile nearest the piece's visual center."""
    center_x = sum(dx for dx, _ in shape) / len(shape)
    center_y = sum(dy for _, dy in shape) / len(shape)
    return min(
        shape,
        key=lambda cell: (
            (cell[0] - center_x) ** 2 + (cell[1] - center_y) ** 2,
            cell[1], cell[0],
        ),
    )


def has_any_move():
    return any(can_place(p["shape"],r,c)
               for p in g["pieces"] if p is not None
               for r in range(8) for c in range(8))


def objective_complete():
    if g["mode"] != "campaign":
        return False
    s,k = g["spec"],g["spec"]["kind"]
    if k == "score": return g["score"] >= s["score_goal"]
    if k == "gems": return g["gems_collected"] >= s["gem_goal"]
    if k == "zone": return g["zone_progress"] >= s["zone_goal"]
    if k == "lines": return g["lines_cleared"] >= s["line_goal"]
    if k == "hybrid":
        return g["score"] >= s["score_goal"] and g["gems_collected"] >= s["gem_goal"]
    return g["best_combo"] >= s["combo_goal"]


def finish_level():
    g["screen"] = "result"
    g["completed_campaign"],g["completed_level"] = g["campaign"],g["level"]
    g["total_gems"] += 2+g["level"]//10
    g["resume_run"] = None
    if g["level"] < 100:
        g["progress_campaign"],g["progress_level"] = g["campaign"],g["level"]+1
        g["result_kind"] = "win"
    elif g["campaign"] < 11:
        g["progress_campaign"],g["progress_level"] = g["campaign"]+1,1
        g["unlocked_campaign"] = max(g["unlocked_campaign"],g["campaign"]+1)
        g["result_kind"] = "win"
    else:
        g["progress_campaign"],g["progress_level"] = 11,100
        g["unlocked_campaign"],g["all_campaigns_complete"] = 11,True
        g["result_kind"] = "complete"


def advance_turn():
    if all(p is None for p in g["pieces"]):
        g["pieces"] = deal_pieces()
        g["status"] = "New pieces — keep going!"
    if g["mode"] == "campaign":
        if objective_complete():
            finish_level()
        elif g["moves_used"] >= g["spec"]["moves"]:
            g.update(screen="result",result_kind="loss",
                     status="Out of moves.",resume_run=None)
        elif not has_any_move():
            g.update(screen="result",result_kind="loss",
                     status="No pieces fit.",resume_run=None)
        else:
            checkpoint()
    elif not has_any_move():
        g.update(screen="result",result_kind="endless_over",
                 status="No pieces fit.")


def place_piece(row,col,piece_index=None):
    i = g["selected"] if piece_index is None else piece_index
    if i not in (0,1,2) or g["pieces"][i] is None:
        g["status"] = "Choose an available piece first."
        return
    p = g["pieces"][i]
    anchor_x, anchor_y = piece_anchor(p["shape"])
    row -= anchor_y
    col -= anchor_x
    if not can_place(p["shape"],row,col):
        g["status"] = "That piece doesn't fit there."
        return

    placed = [(row+dy,col+dx,p["color"]) for dx,dy in p["shape"]]
    for rr,cc,color in placed:
        g["board"][rr][cc] = color
    g["score"] += len(p["shape"])
    g["pieces"][i],g["selected"] = None,None
    if g["mode"] == "campaign":
        g["moves_used"] += 1

    rows = [r for r in range(8)
            if all(g["board"][r][c] is not None for c in range(8))]
    cols = [c for c in range(8)
            if all(g["board"][r][c] is not None for r in range(8))]
    if rows or cols:
        cells = {(r,c) for r in rows for c in range(8)}
        cells.update((r,c) for c in cols for r in range(8))
        gems_found = len(g["gems"] & cells)
        zone_hits = len(g["zone_cells"] & cells)
        clear_colors = {
            (r,c,g["board"][r][c]) for r,c in cells
            if g["board"][r][c] is not None
        }
        g["break_fx"] = [
            {"r":r,"c":c,"color":color,"gem":(r,c) in g["gems"]}
            for r,c,color in clear_colors
        ]
        lines = len(rows)+len(cols)
        for r in rows:
            for c in range(8): g["board"][r][c] = None
        for c in cols:
            for r in range(8): g["board"][r][c] = None
        g["gems"].difference_update(cells)
        g["gems_collected"] += gems_found
        g["total_gems"] += gems_found
        g["zone_progress"] += zone_hits
        g["lines_cleared"] += lines
        g["best_combo"] = max(g["best_combo"],lines)
        g["score"] += lines*10
        g["effect"] = {"kind":"clear","lines":lines,"gems":gems_found}
        g["status"] = f"Cleared {lines} line(s)!"
    else:
        g["break_fx"] = []
        g["effect"] = {"kind":"place"}
        g["status"] = "Piece placed. Keep building."

    g["high_score"] = max(g["high_score"],g["score"])
    advance_turn()


def continue_campaign():
    if g["all_campaigns_complete"]:
        start_game("campaign",11,1)
    elif isinstance(g.get("resume_run"),dict):
        snap = g["resume_run"]
        start_game("campaign",g["progress_campaign"],g["progress_level"],snap)
    else:
        start_game("campaign",g["progress_campaign"],g["progress_level"])


def process_query_action():
    action = st.query_params.get("bb_action")
    if not action:
        return
    nonce = st.query_params.get("bb_nonce")
    if nonce != g.get("last_nonce"):
        g["last_nonce"] = nonce
        if action == "select":
            try:
                i = int(st.query_params.get("piece","-1"))
                if i in (0,1,2) and g.get("pieces") and g["pieces"][i]:
                    g["selected"] = i
                    g["status"] = "Click a board cell or drop this piece onto it."
                    checkpoint()
            except (TypeError,ValueError):
                pass
        elif action in ("place","drop") and g.get("screen") == "game":
            try:
                r,c = int(st.query_params["row"]),int(st.query_params["col"])
                pi = int(st.query_params.get("piece","-1")) if action=="drop" else None
                if pi in (0,1,2):
                    g["selected"] = pi
                if 0<=r<8 and 0<=c<8:
                    place_piece(r,c,pi if pi in (0,1,2) else None)
            except (KeyError,TypeError,ValueError):
                pass
    st.query_params.clear()


def board_html():
    stamp = time.time_ns()
    fx = {(x["r"],x["c"]):x for x in g.get("break_fx",[])}
    out = ['<div class="board-wrap"><div class="board">']
    for r in range(8):
        for c in range(8):
            value = g["board"][r][c]
            gem = (r,c) in g["gems"]
            zone = (r,c) in g["zone_cells"]
            classes = ["cell"]
            style = ""
            label = ""
            if value is not None:
                classes.append("filled")
                style = f"--block:{value};"
                label = "■"
            if zone:
                classes.append("zone")
            href = f"?bb_action=place&row={r}&col={c}&bb_nonce={stamp+r*8+c}"
            drop = (
                "ondragover=\"event.preventDefault()\" "
                "ondrop=\"event.preventDefault();"
                "const p=event.dataTransfer.getData('text/plain');"
                f"window.location.href='?bb_action=drop&piece='+p+'&row={r}&col={c}"
                "&bb_nonce='+Date.now()\""
            )
            out.append(
                f'<a class="{" ".join(classes)}" style="{style}" '
                f'href="{href}" aria-label="Board row {r+1}, column {c+1}" '
                f'{drop}>{label}'
            )
            if gem:
                out.append('<span class="gem">◆</span>')
            broken = fx.get((r,c))
            if broken:
                out.append(
                    f'<span class="break-fragment" '
                    f'style="--block:{broken["color"]}"></span>'
                    '<i class="spark s1"></i><i class="spark s2"></i>'
                    '<i class="spark s3"></i>'
                )
            out.append("</a>")
    out.append("</div></div>")
    g["break_fx"] = []
    return "".join(out)


def piece_cards_html():
    stamp = time.time_ns()
    out = ['<div class="pieces">']
    for i,p in enumerate(g["pieces"]):
        if p is None:
            out.append('<div class="piece-card used"><div class="piece-name">USED</div></div>')
            continue
        shape = p["shape"]
        width = max(x for x,_ in shape)+1
        height = max(y for _,y in shape)+1
        cells = {tuple(x) for x in shape}
        selected = " selected" if g["selected"] == i else ""
        out.append(
            f'<div class="piece-card{selected}" draggable="true" '
            f'ondragstart="event.dataTransfer.setData(\'text/plain\',\'{i}\')">'
            f'<div class="piece-name">PIECE {i+1}</div>'
            f'<a class="piece-card-link" href="?bb_action=select&piece={i}'
            f'&bb_nonce={stamp+i}"><div class="piece-shape" '
            f'style="grid-template-columns:repeat({width},19px)">'
        )
        for y in range(height):
            for x in range(width):
                if (x,y) in cells:
                    out.append(f'<span class="mini-block" style="background:{p["color"]}"></span>')
                else:
                    out.append('<span class="mini-empty"></span>')
        out.append("</div></a></div>")
    out.append("</div>")
    return "".join(out)


def backup_data():
    checkpoint()
    keys = ("high_score","total_gems","unlocked_campaign","progress_campaign",
            "progress_level","all_campaigns_complete","resume_run")
    return {"format":"block-blast-save-v1",
            "progress":{k:g.get(k) for k in keys}}


def load_backup(data):
    p = data.get("progress",{})
    for key in ("high_score","total_gems","unlocked_campaign",
                "progress_campaign","progress_level"):
        if key in p: g[key] = int(p[key])
    g["unlocked_campaign"] = min(11,max(1,g["unlocked_campaign"]))
    g["progress_campaign"] = min(11,max(1,g["progress_campaign"]))
    g["progress_level"] = min(100,max(1,g["progress_level"]))
    g["all_campaigns_complete"] = bool(p.get("all_campaigns_complete",False))
    g["resume_run"] = p.get("resume_run")
    g["screen"],g["effect"] = "menu",None


def render_menu():
    st.markdown(
        "<div class='hero'><div class='eyebrow'>ENDLESS ARCADE</div>"
        "<h1>BLOCK BLAST</h1><div class='subtitle'>"
        "Place · Clear · Keep going</div></div>",
        unsafe_allow_html=True,
    )
    art = (
        '<div class="menu-art">'
        '<div class="menu-block" style="background:#38bdf8"></div>'
        '<div class="menu-block" style="background:#a78bfa"></div>'
        '<div class="menu-block" style="background:#34d399"></div>'
        '<div class="menu-block" style="background:#fb923c"></div>'
        '<div></div><div class="menu-block" style="background:#f472b6"></div>'
        '<div class="menu-block" style="background:#60a5fa"></div>'
        '<div class="menu-block" style="background:#facc15"></div>'
        '<div class="menu-block" style="background:#38bdf8"></div></div>'
    )
    st.markdown(art,unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Personal best",g["high_score"])
    b.metric("Gems banked",g["total_gems"])
    if g["all_campaigns_complete"]:
        progress = "All 11 campaigns complete"
    else:
        progress = (f"Campaign {g['progress_campaign']}/11 · "
                    f"Level {g['progress_level']}/100 · "
                    f"{CAMPAIGNS[g['progress_campaign']-1]}")
    c.metric("Campaign progress",progress)
    left,right = st.columns(2)
    with left:
        if st.button("▶  Continue Campaign",type="primary",
                     use_container_width=True,key="continue_campaign"):
            continue_campaign()
            st.rerun()
    with right:
        if st.button("∞  Endless Mode",use_container_width=True,key="endless_mode"):
            start_game("endless")
            st.rerun()
    st.markdown(
        "<div class='panel'><div class='goal-title'>11 CAMPAIGNS · "
        "100 LEVELS EACH</div><div class='goal-copy'>Score targets, gem "
        "hunts, zone breaks, line quotas, treasure runs, and combo challenges."
        "</div></div>",unsafe_allow_html=True)
    st.caption("Progress stays during this session. Download a sidebar backup "
               "to keep it between sessions.")


def render_game():
    left,title,_ = st.columns([1,3,1])
    with left:
        if st.button("← Main menu",key="return_main"):
            checkpoint()
            g["screen"] = "menu"
            st.rerun()
    with title:
        st.markdown(
            "<div class='hero'><div class='eyebrow'>BLOCK BLAST</div></div>",
            unsafe_allow_html=True,
        )

    a,b,c = st.columns(3)
    a.metric("Score",g["score"])
    b.metric("Personal best",g["high_score"])
    if g["mode"] == "campaign":
        name = CAMPAIGNS[g["campaign"]-1]
        c.metric(f"Campaign {g['campaign']} · {name}",f"Level {g['level']} / 100")
        s,k = g["spec"],g["spec"]["kind"]
        moves = s["moves"]-g["moves_used"]
        if k=="score": detail=f"Score {g['score']} / {s['score_goal']} · Moves left {moves}"
        elif k=="gems": detail=f"Gems {g['gems_collected']} / {s['gem_goal']} · Moves left {moves}"
        elif k=="zone": detail=f"{g['zone'][4].title()} blocks {g['zone_progress']} / {s['zone_goal']} · Moves {moves}"
        elif k=="lines": detail=f"Lines {g['lines_cleared']} / {s['line_goal']} · Moves {moves}"
        elif k=="hybrid": detail=f"Score {g['score']}/{s['score_goal']} · Gems {g['gems_collected']}/{s['gem_goal']} · Moves {moves}"
        else: detail=f"Best multi-line clear {g['best_combo']} / {s['combo_goal']} · Moves {moves}"
        title_text=f"LEVEL {g['level']} · {s['objective_name']}"
    else:
        c.metric("Mode","Endless")
        title_text,detail="ENDLESS · SURVIVE AS LONG AS YOU CAN",f"Score {g['score']} · No move limit"

    st.markdown(
        f"<div class='panel'><div class='goal-title'>{title_text}</div>"
        f"<div class='goal-copy'>{detail}</div>"
        f"<div class='hint'>{g['status']}</div></div>",
        unsafe_allow_html=True,
    )
    effect = g.get("effect")
    if effect:
        if effect["kind"]=="clear":
            msg=f"💥 {effect['lines']} line(s) cleared!"
            if effect["gems"]: msg += f" &nbsp; ✨ 💎 +{effect['gems']} gem(s)"
        else:
            msg="🧱 Block placed"
        st.markdown(f"<div class='fx'>{msg}</div>",unsafe_allow_html=True)
        g["effect"] = None

    event = BLOCK_UI(
        board=g["board"],
        pieces=g["pieces"],
        gems=[list(cell) for cell in g["gems"]],
        zone_cells=[list(cell) for cell in g["zone_cells"]],
        selected=g["selected"],
        break_fx=g.get("break_fx", []),
        key="block_blast_game_ui",
        default=None,
    )
    g["break_fx"] = []

    if isinstance(event, dict):
        event_id = event.get("id")
        if event_id and event_id != g.get("last_component_event"):
            g["last_component_event"] = event_id
            action = event.get("action")
            if action == "select":
                try:
                    index = int(event.get("piece", -1))
                    if index in (0, 1, 2) and g["pieces"][index] is not None:
                        g["selected"] = index
                        g["status"] = (
                            "Click a board cell or drag the piece onto it."
                        )
                        checkpoint()
                except (TypeError, ValueError):
                    pass
            elif action in ("place", "drop"):
                try:
                    row, col = int(event["row"]), int(event["col"])
                    piece_index = None
                    if action == "drop":
                        piece_index = int(event["piece"])
                    if 0 <= row < 8 and 0 <= col < 8:
                        place_piece(row, col, piece_index)
                except (KeyError, TypeError, ValueError):
                    pass
            st.rerun()


def render_result():
    result = g["result_kind"]
    if result == "win":
        st.success(f"Level complete — Campaign {g['completed_campaign']}, "
                   f"Level {g['completed_level']}.")
        st.metric("Level score",g["score"])
        a,c = st.columns(2)
        with a:
            if st.button("Next level",type="primary",use_container_width=True):
                start_game("campaign",g["progress_campaign"],g["progress_level"])
                st.rerun()
        with c:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    elif result == "complete":
        st.success("You cleared all 1,100 campaign levels!")
        if st.button("Replay Campaign 11",type="primary",use_container_width=True):
            start_game("campaign",11,1); st.rerun()
        if st.button("Main menu",use_container_width=True):
            g["screen"]="menu"; st.rerun()
    elif result == "loss":
        st.warning(f"Level ended: {g['status']}")
        a,b = st.columns(2)
        with a:
            if st.button("Try again",type="primary",use_container_width=True):
                start_game("campaign",g["campaign"],g["level"]); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    else:
        st.info(f"Endless run complete. Final score: {g['score']}")
        a,b = st.columns(2)
        with a:
            if st.button("Play again",type="primary",use_container_width=True):
                start_game("endless"); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()


# A checkpoint is kept for the sidebar backup and Main menu action.
if g.get("screen") == "game" and g.get("mode") == "campaign":
    checkpoint()

with st.sidebar:
    st.markdown("## 🧱 Block Blast")
    st.caption("11 campaigns · 100 levels each")
    st.markdown("### Progress backup")
    st.caption("Download a save file to keep progress between sessions.")
    st.download_button(
        "Download progress",
        data=json.dumps({
            "format":"block-blast-save-v1",
            "progress":{
                key:g.get(key) for key in (
                    "high_score","total_gems","unlocked_campaign",
                    "progress_campaign","progress_level",
                    "all_campaigns_complete","resume_run")
            }
        },indent=2),
        file_name="block_blast_progress.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded = st.file_uploader("Load a progress file",type=["json"])
    if st.button("Load backup",disabled=uploaded is None,
                 use_container_width=True,key="load_backup"):
        try:
            data = json.loads(uploaded.getvalue().decode("utf-8"))["progress"]
            for key in ("high_score","total_gems","unlocked_campaign",
                        "progress_campaign","progress_level"):
                if key in data: g[key] = int(data[key])
            g["unlocked_campaign"] = min(11,max(1,g["unlocked_campaign"]))
            g["progress_campaign"] = min(11,max(1,g["progress_campaign"]))
            g["progress_level"] = min(100,max(1,g["progress_level"]))
            g["all_campaigns_complete"] = bool(
                data.get("all_campaigns_complete",False))
            g["resume_run"] = data.get("resume_run")
            g["screen"],g["effect"] = "menu",None
            st.rerun()
        except (ValueError,TypeError,KeyError,json.JSONDecodeError):
            st.error("That save file couldn't be loaded.")
    st.markdown("---")
    st.markdown("### How to play")
    st.markdown("Select then click a board cell, or drag a piece onto the board. "
                "Clear full rows and columns. Gem markers are collected when "
                "their row or column clears.")

if g["screen"] == "menu":
    render_menu()
elif g["screen"] == "game":
    render_game()
else:
    render_result()

