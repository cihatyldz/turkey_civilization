from setuptools import find_packages, setup

setup(
    name="turkciv",
    version="0.6.0",
    description="Türkiye'yi bir 4X strateji oyunu haritası gibi çizen veri hattı ve statik site.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    python_requires=">=3.10",
    package_dir={"": "src"},
    packages=find_packages("src"),
    install_requires=[
        "numpy>=1.26",
        "Pillow>=10.0",
        "PyYAML>=6.0",
        "requests>=2.31",
        "tifffile>=2024.1",
        "openpyxl>=3.1",
        "pypdf>=5.0",
        "pyarrow>=15.0",
    ],
    extras_require={"dev": ["pytest>=8.0"]},
    entry_points={"console_scripts": ["turkciv=turkciv.cli:main"]},
)
