import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.nio.file.*;

public class Server {
    public static void main(String[] args) throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress("0.0.0.0", 8080), 0);
        server.createContext("/", ex -> {
            String path = ex.getRequestURI().getPath();
            if (path.equals("/")) path = "/index.html";
            File file = new File("." + path);
            if (file.exists() && !file.isDirectory()) {
                String type = Files.probeContentType(file.toPath());
                if (type != null) ex.getResponseHeaders().set("Content-Type", type);
                byte[] bytes = Files.readAllBytes(file.toPath());
                ex.sendResponseHeaders(200, bytes.length);
                ex.getResponseBody().write(bytes);
            } else {
                ex.sendResponseHeaders(404, 0);
            }
            ex.close();
        });
        System.out.println("Serving at http://localhost:8080");
        server.start();
    }
}
