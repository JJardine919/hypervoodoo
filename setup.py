from setuptools import setup, find_packages

setup(
    name="hypervoodoo",
    version="0.1.0",
    description="Reference-free spectral integrity QC for hyperspectral imaging",
    author="Voodoo Contributors",
    license="AGPL-3.0",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "numpy>=1.21",
        "scipy>=1.7",
        "rasterio>=1.2",
        "click>=8.0",
        "pyyaml>=5.4",
    ],
    entry_points={
        "console_scripts": [
            "hypervoodoo=hypervoodoo.cli:main",
        ],
    },
    include_package_data=True,
)
