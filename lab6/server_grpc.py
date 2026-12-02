import grpc
from concurrent import futures

import service_pb2
import service_pb2_grpc


class SpeedTestServicer(service_pb2_grpc.SpeedTestServicer):
    def Ping(self, request, context):
        return service_pb2.PingReply(
            message=f"gRPC Pong: {request.message}"
        )


def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    service_pb2_grpc.add_SpeedTestServicer_to_server(
        SpeedTestServicer(), server
    )

    server.add_insecure_port("127.0.0.1:50051")

    print("gRPC server running on port 50051...")

    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
