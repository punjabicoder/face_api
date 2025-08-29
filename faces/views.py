from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from PIL import Image
import io, numpy as np

from .models import Person, FaceEmbedding
from .serializers import PersonSerializer
from .utils import cosine_sim, sim_to_conf

# NEW: InsightFace
from insightface.app import FaceAnalysis

# Prepare once (CPU: ctx_id=-1)
face_app = FaceAnalysis(name="buffalo_l")
face_app.prepare(ctx_id=-1)  # GPU users: set to 0

class EnrollView(APIView):
    def post(self, request):
        name = request.data.get("name")
        img_file = request.FILES.get("image")
        if not name or not img_file:
            return Response({"detail": "name and image required"}, status=400)

        # Read into numpy
        img_bytes = img_file.read()
        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        np_img = np.array(pil_img)

        faces = face_app.get(np_img)  # list of Face objects
        if not faces:
            return Response({"detail":"No face found in image"}, status=400)

        person, _ = Person.objects.get_or_create(name=name)

        # Save ALL detected faces for this person
        created = 0
        for f in faces:
            emb = f.normed_embedding.tolist()  # 512-D
            fe = FaceEmbedding.objects.create(
                person=person,
                embedding=emb,
                image=None  # optional; if you want to save the upload, re-wrap the file
            )
            created += 1

        return Response({
            "person": PersonSerializer(person).data,
            "faces_enrolled": created
        }, status=201)

class PeopleListView(APIView):
    def get(self, request):
        qs = Person.objects.prefetch_related("embeddings").all().order_by("name")
        return Response(PersonSerializer(qs, many=True).data)

class RecognizeView(APIView):
    def post(self, request):
        img_file = request.FILES.get("image")
        if not img_file:
            return Response({"detail":"image required"}, status=400)

        img_bytes = img_file.read()
        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        np_img = np.array(pil_img)
        h, w = np_img.shape[:2]

        faces = face_app.get(np_img)
        if not faces:
            return Response({"image_size": {"width": w, "height": h}, "faces": []})

        # Load all known embeddings
        all_embs = list(FaceEmbedding.objects.select_related("person").all())
        if not all_embs:
            return Response({"detail":"No enrolled faces yet"}, status=400)

        known_vectors = np.array([e.embedding for e in all_embs], dtype=np.float32)
        owners = [e.person.name for e in all_embs]

        results = []
        # threshold tuned for InsightFace normed embeddings; start ~0.35
        threshold = 0.35

        for f in faces:
            emb = f.normed_embedding.astype(np.float32)
            # cosine similarities against all known
            sims = (known_vectors @ emb) / (
                np.linalg.norm(known_vectors, axis=1) * (np.linalg.norm(emb) or 1e-8)
            )
            idx = int(np.argmax(sims))
            best_sim = float(sims[idx])
            best_name = owners[idx]
            conf = sim_to_conf(best_sim, threshold=threshold)
            label = best_name if best_sim >= threshold else "Unknown"

            # bbox is (x1,y1,x2,y2)
            x1, y1, x2, y2 = map(int, f.bbox.astype(int))
            results.append({
                "box": {"top": y1, "right": x2, "bottom": y2, "left": x1},
                "candidate": best_name,
                "similarity": round(best_sim, 4),
                "confidence": conf,
                "label": label
            })

        return Response({
            "image_size": {"width": w, "height": h},
            "faces": results
        })
