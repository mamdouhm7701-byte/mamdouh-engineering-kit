using Microsoft.AspNetCore.Mvc;

[Route("api/invoices")]
public class InvoicesController : ControllerBase
{
    [HttpGet("{id}")]
    public IActionResult Get(int id) => Ok();
}
