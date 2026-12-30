# SSD Gentle Refresh 15.0.3 — dependencies

The notification icon uses Windows Forms through the existing WebView2 integration. No additional Python package is required.

See the build-specific SBOM.cdx.json and THIRD_PARTY_NOTICES.zip for the packaged components.

## Dependency review for 15.0.3

The build produces SBOM.cdx.json and THIRD_PARTY_NOTICES.zip from PyInstaller Analysis and installed package metadata. Inventory hashes cover the executable and individual source files supplied to the bundler. File versions shown as twelve hex digits are content identifiers. The ZIP collects available package licenses and CPython notices. Retain the notices alongside releases.

| Component | License or distribution terms | Review |
|---|---|---|
| CPython, typing_extensions | PSF and bundled notices | See CPython LICENSE and installed notice |
| pywebview | BSD-3-Clause | Include copyright and disclaimer |
| pythonnet, Bottle, clr_loader | MIT | Include package notices |
| [proxy_tools](https://pypi.org/project/proxy-tools/) | MIT | Wheel metadata says MIT. The [upstream BSD notice](https://github.com/jtushman/proxy_tools/blob/master/LICENSE.txt) is also included in full. |
| pycparser, cffi | BSD-3-Clause, MIT-0 respectively | Installed metadata and licenses |
| packaging, setuptools | Apache-2.0 OR BSD-2-Clause, MIT plus vendored notices | Collected installed licenses. Includes vendored notices available in the installation |
| PyInstaller | GPL with bootloader exception | COPYING.txt included. Build tool and embedded bootstrap |
| domJSON 0.1.2 | MIT, Alex Zaslavsky, 2013 | See notice below |
| SQLite, OpenSSL, libffi | Public domain, Apache-2.0, MIT respectively | OpenSSL and libffi notices included in the archive |
| WebView2 loader and interop | [Microsoft SDK 1.0.3856.49](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.3856.49) | Distribution terms separate from pywebview. Installed Edge runtime is external |
| Windows CRT, API sets | Microsoft runtime terms | [Microsoft redistribution list](https://learn.microsoft.com/visualstudio/releases/2022/redistribution). Uses the OS Universal CRT. VCRUNTIME files from the Python installation. |

The five WebView2 DLLs matched the official NuGet package byte for byte. Its license and notices are included. Android JARs are excluded. The project icon is retained from the prior distribution. This component review records shipped dependencies and available notices. It is not a legal certification.

## MIT notices for third-party components

domJSON copyright (c) 2013 Alex Zaslavsky. proxy_tools author Jonathan Tushman. The webview polyfills credit Kyle Simpson (getify) and copyright (c) 2017-2018 Rousan Ali.


Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
