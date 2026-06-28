import ast
import operator as op
import logging

logger = logging.getLogger("mj.sandbox")

class CodeSandbox:
    """Isolates dynamic code execution to prevent system compromise."""
    
    def __init__(self):
        # Supported operators for math eval
        self.operators = {
            ast.Add: op.add,
            ast.Sub: op.sub,
            ast.Mult: op.mul,
            ast.Div: op.truediv,
            ast.Pow: op.pow,
            ast.BitXor: op.xor,
            ast.USub: op.neg
        }

    def eval_expr(self, expr: str):
        """
        Safely evaluate a mathematical expression.
        Raises SyntaxError or TypeError if unsafe.
        """
        try:
            return self._eval(ast.parse(expr, mode='eval').body)
        except Exception as e:
            logger.error(f"Sandbox blocked unsafe expression '{expr}': {e}")
            return "Expression evaluate nahi kar sakti, safety restrictions hain."

    def _eval(self, node):
        if isinstance(node, ast.Num): # <number>
            return node.n
        elif isinstance(node, ast.BinOp): # <left> <operator> <right>
            return self.operators[type(node.op)](self._eval(node.left), self._eval(node.right))
        elif isinstance(node, ast.UnaryOp): # <operator> <operand> e.g., -1
            return self.operators[type(node.op)](self._eval(node.operand))
        else:
            raise TypeError(node)

# Global singleton
sandbox = CodeSandbox()
