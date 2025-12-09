from fastmcp import FastMCP
mcp = FastMCP(name="calculator")
@mcp.tool()

def add(a: float, b: float) -> float:
    """addition"""
    return a + b
@mcp.tool()
def subtract(a: float, b: float) -> float:
    """sustraction"""
    return a - b    
@mcp.tool()
def multiply(a: float, b: float) -> float:
    """multiplication"""
    return a * b
@mcp.tool()
def divide(a: float, b: float) -> float:
    """division"""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b

if __name__ == "__main__":
    mcp.run(transport="http")